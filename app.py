import streamlit as st
import os
from dotenv import load_dotenv
from pdf_loader import load_pdf
from vector_store import build_index
from rag_chain import answer
from quiz_generator import generate_quiz

load_dotenv()

st.set_page_config(page_title="AskMyPDF", page_icon="🧠", layout="wide")

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'Sora', sans-serif; }

.stApp {
    background: #0a0a0f;
    background-image:
        radial-gradient(ellipse 80% 50% at 20% 0%, rgba(99,102,241,0.12) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 100%, rgba(16,185,129,0.08) 0%, transparent 60%);
}
#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background: transparent !important; }
.block-container { padding: 2rem 2rem 5rem 2rem; max-width: 100% !important; }

[data-testid="stSidebar"] { background: #0f0f1a !important; border-right: 1px solid rgba(99,102,241,0.2) !important; }
[data-testid="stSidebar"] > div { padding: 1.5rem 1rem; }

.brand { display:flex; align-items:center; gap:10px; margin-bottom:1.4rem; padding-bottom:1.2rem; border-bottom:1px solid rgba(255,255,255,0.06); }
.brand-icon { width:36px; height:36px; background:linear-gradient(135deg,#6366f1,#10b981); border-radius:10px; display:flex; align-items:center; justify-content:center; font-size:18px; }
.brand-name { font-size:1.15rem; font-weight:700; background:linear-gradient(90deg,#a5b4fc,#6ee7b7); -webkit-background-clip:text; -webkit-text-fill-color:transparent; letter-spacing:-0.3px; }
.brand-tag { font-size:0.65rem; color:rgba(255,255,255,0.3); letter-spacing:1.5px; text-transform:uppercase; margin-top:-2px; }

/* Nav tabs in sidebar */
.nav-tab { display:flex; flex-direction:column; gap:6px; margin-bottom:1.2rem; }
.nav-item { display:flex; align-items:center; gap:10px; padding:0.55rem 0.8rem; border-radius:10px; cursor:pointer; font-size:0.85rem; font-weight:500; color:rgba(255,255,255,0.45); border:1px solid transparent; transition:all 0.15s ease; text-decoration:none; }
.nav-item:hover { background:rgba(255,255,255,0.04); color:rgba(255,255,255,0.7); }
.nav-item.active { background:rgba(99,102,241,0.15); border-color:rgba(99,102,241,0.3); color:#a5b4fc; }
.nav-icon { font-size:1rem; width:20px; text-align:center; }

.section-label { font-size:0.65rem; font-weight:600; letter-spacing:2px; text-transform:uppercase; color:rgba(255,255,255,0.25); margin:1.2rem 0 0.6rem 0; }

[data-testid="stFileUploader"] { background:rgba(99,102,241,0.05) !important; border:1.5px dashed rgba(99,102,241,0.3) !important; border-radius:12px !important; }
[data-testid="stFileUploader"]:hover { border-color:rgba(99,102,241,0.6) !important; }
[data-testid="stFileUploader"] label { color:rgba(255,255,255,0.5) !important; font-size:0.8rem !important; }

.stButton > button { background:linear-gradient(135deg,#6366f1 0%,#4f46e5 100%) !important; color:white !important; border:none !important; border-radius:10px !important; font-family:'Sora',sans-serif !important; font-weight:600 !important; font-size:0.85rem !important; padding:0.6rem 1.2rem !important; transition:all 0.2s ease !important; box-shadow:0 4px 15px rgba(99,102,241,0.3) !important; }
.stButton > button:hover { transform:translateY(-1px) !important; box-shadow:0 6px 20px rgba(99,102,241,0.45) !important; }

.doc-card { background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.07); border-radius:10px; padding:0.6rem 0.9rem; margin:0.4rem 0; display:flex; align-items:center; gap:8px; font-size:0.78rem; color:rgba(255,255,255,0.65); }
.doc-dot { width:6px; height:6px; background:#10b981; border-radius:50%; flex-shrink:0; box-shadow:0 0 6px rgba(16,185,129,0.6); }
.stats-row { display:flex; gap:8px; margin:0.8rem 0; flex-wrap:wrap; }
.stat-chip { background:rgba(99,102,241,0.1); border:1px solid rgba(99,102,241,0.2); border-radius:20px; padding:0.25rem 0.7rem; font-size:0.7rem; color:#a5b4fc; font-weight:500; }

.clear-btn > button { background:rgba(239,68,68,0.08) !important; color:rgba(239,68,68,0.7) !important; border:1px solid rgba(239,68,68,0.2) !important; box-shadow:none !important; }
.clear-btn > button:hover { background:rgba(239,68,68,0.15) !important; color:rgba(239,68,68,0.9) !important; transform:none !important; box-shadow:none !important; }

/* Hero */
.hero { text-align:center; padding:5rem 2rem 3rem; max-width:600px; margin:0 auto; }
.hero-badge { display:inline-block; background:rgba(99,102,241,0.12); border:1px solid rgba(99,102,241,0.3); border-radius:20px; padding:0.3rem 1rem; font-size:0.72rem; font-weight:600; letter-spacing:1.5px; text-transform:uppercase; color:#a5b4fc; margin-bottom:1.5rem; }
.hero-title { font-size:2.8rem; font-weight:700; line-height:1.15; letter-spacing:-1.5px; color:#ffffff; margin-bottom:1rem; }
.hero-title span { background:linear-gradient(135deg,#a5b4fc 0%,#6ee7b7 100%); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
.hero-sub { font-size:0.95rem; color:rgba(255,255,255,0.4); line-height:1.7; font-weight:300; margin-bottom:2.5rem; }
.hero-steps { display:flex; justify-content:center; gap:2rem; flex-wrap:wrap; }
.hero-step { display:flex; flex-direction:column; align-items:center; gap:6px; }
.step-num { width:32px; height:32px; background:rgba(99,102,241,0.15); border:1px solid rgba(99,102,241,0.3); border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:0.75rem; font-weight:700; color:#a5b4fc; }
.step-text { font-size:0.72rem; color:rgba(255,255,255,0.4); text-align:center; max-width:80px; line-height:1.4; }

/* Chat */
.chat-wrap { max-width:820px; margin:0 auto; padding:0 1rem; }
[data-testid="stChatMessage"] { background:transparent !important; border:none !important; padding:0.8rem 0 !important; }
[data-testid="stChatInput"] { background:rgba(255,255,255,0.04) !important; border:1.5px solid rgba(255,255,255,0.1) !important; border-radius:14px !important; }
[data-testid="stChatInput"]:focus-within { border-color:rgba(99,102,241,0.5) !important; box-shadow:0 0 0 3px rgba(99,102,241,0.1) !important; }
[data-testid="stChatInput"] textarea { color:rgba(255,255,255,0.85) !important; font-family:'Sora',sans-serif !important; font-size:0.9rem !important; }
[data-testid="stChatInput"] textarea::placeholder { color:rgba(255,255,255,0.25) !important; }

/* Source expander */
[data-testid="stExpander"] { background:rgba(16,185,129,0.04) !important; border:1px solid rgba(16,185,129,0.15) !important; border-radius:10px !important; margin-top:6px !important; }
[data-testid="stExpander"] summary { font-size:0.78rem !important; color:rgba(110,231,183,0.7) !important; font-weight:500 !important; }
.source-item { background:rgba(255,255,255,0.03); border-left:2px solid rgba(16,185,129,0.4); border-radius:0 8px 8px 0; padding:0.6rem 0.9rem; margin:0.4rem 0; }
.source-title { font-size:0.78rem; font-weight:600; color:#6ee7b7; margin-bottom:3px; }
.source-text { font-size:0.72rem; color:rgba(255,255,255,0.35); line-height:1.5; font-family:'JetBrains Mono',monospace; }

/* API key */
.apikey-wrap { max-width:460px; margin:6rem auto; text-align:center; }
.apikey-card { background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08); border-radius:20px; padding:2.5rem 2rem; }
.apikey-icon { font-size:2.5rem; margin-bottom:1rem; }
.apikey-title { font-size:1.3rem; font-weight:700; color:#fff; margin-bottom:0.5rem; }
.apikey-sub { font-size:0.82rem; color:rgba(255,255,255,0.35); margin-bottom:1.5rem; line-height:1.6; }

/* Quiz styles */
.quiz-header { text-align:center; padding:2rem 1rem 1.5rem; }
.quiz-title { font-size:1.8rem; font-weight:700; color:#fff; letter-spacing:-0.5px; margin-bottom:0.4rem; }
.quiz-sub { font-size:0.85rem; color:rgba(255,255,255,0.35); }
.diff-badge { display:inline-block; padding:0.2rem 0.7rem; border-radius:20px; font-size:0.7rem; font-weight:700; letter-spacing:1px; text-transform:uppercase; margin-bottom:0.8rem; }
.diff-easy { background:rgba(16,185,129,0.15); color:#6ee7b7; border:1px solid rgba(16,185,129,0.3); }
.diff-medium { background:rgba(245,158,11,0.15); color:#fcd34d; border:1px solid rgba(245,158,11,0.3); }
.diff-tough { background:rgba(239,68,68,0.15); color:#fca5a5; border:1px solid rgba(239,68,68,0.3); }
.q-card { background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08); border-radius:14px; padding:1.2rem 1.4rem; margin-bottom:1.2rem; }
.q-num { font-size:0.7rem; font-weight:600; color:rgba(255,255,255,0.25); letter-spacing:1.5px; text-transform:uppercase; margin-bottom:0.5rem; }
.q-text { font-size:0.95rem; font-weight:500; color:rgba(255,255,255,0.88); line-height:1.55; margin-bottom:1rem; }

/* Result cards */
.result-correct { background:rgba(16,185,129,0.08); border:1px solid rgba(16,185,129,0.25); border-radius:14px; padding:1.2rem 1.4rem; margin-bottom:1rem; }
.result-wrong { background:rgba(239,68,68,0.08); border:1px solid rgba(239,68,68,0.25); border-radius:14px; padding:1.2rem 1.4rem; margin-bottom:1rem; }
.result-icon { font-size:1.2rem; margin-right:6px; }
.result-q { font-size:0.88rem; font-weight:600; color:rgba(255,255,255,0.8); margin-bottom:0.5rem; }
.result-answer { font-size:0.82rem; color:rgba(255,255,255,0.55); margin:2px 0; }
.result-ref { font-size:0.75rem; color:rgba(99,102,241,0.7); margin-top:6px; font-family:'JetBrains Mono',monospace; }
.result-exp { font-size:0.78rem; color:rgba(255,255,255,0.4); margin-top:6px; line-height:1.5; border-top:1px solid rgba(255,255,255,0.05); padding-top:6px; }

/* Score card */
.score-card { background:rgba(99,102,241,0.1); border:1px solid rgba(99,102,241,0.25); border-radius:16px; padding:1.5rem; text-align:center; margin-bottom:1.5rem; }
.score-num { font-size:3rem; font-weight:700; color:#a5b4fc; line-height:1; }
.score-label { font-size:0.85rem; color:rgba(255,255,255,0.4); margin-top:4px; }
.score-breakdown { display:flex; justify-content:center; gap:1.5rem; margin-top:1rem; flex-wrap:wrap; }
.score-seg { text-align:center; }
.score-seg-num { font-size:1.2rem; font-weight:700; }
.score-seg-lbl { font-size:0.68rem; color:rgba(255,255,255,0.3); text-transform:uppercase; letter-spacing:1px; }

p, li, span { color:rgba(255,255,255,0.75) !important; }
h1,h2,h3 { color:#ffffff !important; }
strong { color:rgba(255,255,255,0.9) !important; }
code { font-family:'JetBrains Mono',monospace !important; color:#a5b4fc !important; background:rgba(99,102,241,0.1) !important; border-radius:4px; padding:1px 5px; }
[data-testid="stAlert"] { border-radius:10px !important; font-size:0.82rem !important; }
::-webkit-scrollbar { width:5px; }
::-webkit-scrollbar-thumb { background:rgba(99,102,241,0.3); border-radius:3px; }
</style>
""", unsafe_allow_html=True)


# ── API key ───────────────────────────────────────────────────────────────────
groq_key = os.getenv("GROQ_API_KEY", "")
if not groq_key or groq_key == "your_groq_api_key_here":
    st.markdown("""
    <div class="apikey-wrap"><div class="apikey-card">
        <div class="apikey-icon">🔑</div>
        <div class="apikey-title">Enter your Groq API Key</div>
        <div class="apikey-sub">Free at <strong>console.groq.com</strong> — no credit card needed.</div>
    </div></div>""", unsafe_allow_html=True)
    groq_key = st.text_input("", placeholder="gsk_...", type="password", label_visibility="collapsed")
    if groq_key:
        os.environ["GROQ_API_KEY"] = groq_key
        st.rerun()
    else:
        st.stop()


# ── Session state ─────────────────────────────────────────────────────────────
defaults = {
    "index": None, "chunks": [], "chat_history": [], "messages": [],
    "page": "chat",  # "chat" or "quiz"
    "quiz_questions": [], "quiz_answers": {}, "quiz_submitted": False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="brand">
        <div class="brand-icon">🧠</div>
        <div><div class="brand-name">AskMyPDF</div><div class="brand-tag">Chat with your PDFs</div></div>
    </div>""", unsafe_allow_html=True)

    # ── Navigation — always visible ───────────────────────────────────────────
    st.markdown('<div class="section-label">Navigation</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        chat_active = "primary" if st.session_state.page == "chat" else "secondary"
        if st.button("💬 Chat", use_container_width=True, type=chat_active):
            st.session_state.page = "chat"
            st.rerun()
    with col2:
        quiz_active = "primary" if st.session_state.page == "quiz" else "secondary"
        if st.button("🧪 Quiz", use_container_width=True, type=quiz_active):
            st.session_state.page = "quiz"
            st.rerun()

    # ── Upload — always visible ───────────────────────────────────────────────
    st.markdown('<div class="section-label">Documents</div>', unsafe_allow_html=True)

    uploaded_files = st.file_uploader(
        "Drop PDFs here", type="pdf",
        accept_multiple_files=True, label_visibility="collapsed",
    )

    if uploaded_files:
        st.markdown(f"""<div class="stats-row">
            <div class="stat-chip">📄 {len(uploaded_files)} file{'s' if len(uploaded_files)>1 else ''} selected</div>
        </div>""", unsafe_allow_html=True)

        btn_label = "⚡ Add to Index" if st.session_state.index is not None else "⚡ Process & Index"
        if st.button(btn_label, use_container_width=True):
            all_chunks = []
            with st.spinner("Extracting and embedding..."):
                for f in uploaded_files:
                    all_chunks.extend(load_pdf(f.read(), f.name))
                if all_chunks:
                    if st.session_state.index is not None:
                        combined = st.session_state.chunks + all_chunks
                        idx, chunks = build_index(combined)
                    else:
                        idx, chunks = build_index(all_chunks)
                        st.session_state.chat_history = []
                        st.session_state.messages = []
                    st.session_state.index = idx
                    st.session_state.chunks = chunks
                    st.session_state.quiz_questions = []
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = False
                    st.rerun()
                else:
                    st.error("No text found in uploaded files.")

    # ── Loaded docs ───────────────────────────────────────────────────────────
    if st.session_state.index is not None:
        doc_names = list({c["source"] for c in st.session_state.chunks})
        st.markdown(f"""<div class="stats-row">
            <div class="stat-chip">✅ Ready</div>
            <div class="stat-chip">{len(st.session_state.chunks)} chunks</div>
            <div class="stat-chip">{len(doc_names)} doc{'s' if len(doc_names)>1 else ''}</div>
        </div>""", unsafe_allow_html=True)

        st.markdown('<div class="section-label">Loaded</div>', unsafe_allow_html=True)
        for name in doc_names:
            short = name[:28] + "…" if len(name) > 28 else name
            st.markdown(f'<div class="doc-card"><div class="doc-dot"></div>{short}</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="clear-btn">', unsafe_allow_html=True)
        if st.button("↺ Clear & Reset", use_container_width=True):
            for k in ["index", "chunks", "chat_history", "messages", "quiz_questions", "quiz_answers"]:
                st.session_state[k] = None if k == "index" else []
            st.session_state.quiz_submitted = False
            st.session_state.page = "chat"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='margin-top:2rem'></div>", unsafe_allow_html=True)
    st.markdown("""
    <div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.06);border-radius:10px;padding:0.7rem 0.9rem;">
        <div style="font-size:0.62rem;letter-spacing:1.5px;text-transform:uppercase;color:rgba(255,255,255,0.2);margin-bottom:4px;">Model</div>
        <div style="font-size:0.78rem;color:rgba(255,255,255,0.5);font-weight:500;">Llama 3.3 70B</div>
        <div style="font-size:0.68rem;color:rgba(16,185,129,0.6);margin-top:2px;">● via Groq</div>
    </div>""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
#  MAIN CONTENT
# ════════════════════════════════════════════════════════════

# No docs uploaded yet — show hero regardless of page
if st.session_state.index is None:
    st.markdown("""
    <div class="hero">
        <div class="hero-badge">✦ AI-Powered Document Analysis</div>
        <div class="hero-title">Ask anything about<br><span>your documents</span></div>
        <div class="hero-sub">Upload PDFs and get instant answers grounded in your content — with exact page citations. No hallucinations.</div>
        <div class="hero-steps">
            <div class="hero-step"><div class="step-num">1</div><div class="step-text">Upload PDFs from sidebar</div></div>
            <div class="hero-step"><div class="step-num">2</div><div class="step-text">Click Process & Index</div></div>
            <div class="hero-step"><div class="step-num">3</div><div class="step-text">Chat or take a Quiz</div></div>
        </div>
    </div>""", unsafe_allow_html=True)


# ══════════════════════ CHAT PAGE ════════════════════════════
elif st.session_state.page == "chat":
    st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                with st.expander("📎 View sources", expanded=False):
                    for src in msg["sources"]:
                        snippet = src["text"][:220] + "…" if len(src["text"]) > 220 else src["text"]
                        st.markdown(f"""<div class="source-item">
                            <div class="source-title">📄 {src['source']} &nbsp;·&nbsp; Page {src['page']}</div>
                            <div class="source-text">{snippet}</div>
                        </div>""", unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    query = st.chat_input("Ask anything about your documents…")
    if query:
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.markdown(query)

        with st.chat_message("assistant"):
            with st.spinner(""):
                response, sources = answer(query, st.session_state.index, st.session_state.chunks, st.session_state.chat_history)
            st.markdown(response)
            if sources:
                with st.expander("📎 View sources", expanded=False):
                    for src in sources:
                        snippet = src["text"][:220] + "…" if len(src["text"]) > 220 else src["text"]
                        st.markdown(f"""<div class="source-item">
                            <div class="source-title">📄 {src['source']} &nbsp;·&nbsp; Page {src['page']}</div>
                            <div class="source-text">{snippet}</div>
                        </div>""", unsafe_allow_html=True)

        st.session_state.chat_history.append({"role": "user", "content": query})
        st.session_state.chat_history.append({"role": "assistant", "content": response})
        st.session_state.messages.append({"role": "assistant", "content": response, "sources": sources})


# ══════════════════════ QUIZ PAGE ════════════════════════════
elif st.session_state.page == "quiz":

    st.markdown("""
    <div class="quiz-header">
        <div class="quiz-title">🧪 Revision Quiz</div>
        <div class="quiz-sub">10 MCQs from your documents · 4 Easy · 4 Medium · 2 Tough</div>
    </div>""", unsafe_allow_html=True)

    # ── Generate quiz ─────────────────────────────────────────────────────────
    if not st.session_state.quiz_questions:
        col_a, col_b, col_c = st.columns([1, 2, 1])
        with col_b:
            if st.button("⚡ Generate Quiz", use_container_width=True):
                with st.spinner("Generating 10 questions from your documents…"):
                    try:
                        qs = generate_quiz(st.session_state.chunks)
                        st.session_state.quiz_questions = qs
                        st.session_state.quiz_answers = {}
                        st.session_state.quiz_submitted = False
                        st.rerun()
                    except Exception as e:
                        st.error(f"Quiz generation failed: {e}")

    # ── Quiz in progress ──────────────────────────────────────────────────────
    elif not st.session_state.quiz_submitted:
        questions = st.session_state.quiz_questions

        with st.form("quiz_form"):
            for q in questions:
                diff = q["difficulty"]
                diff_label = {"easy": "🟢 Easy", "medium": "🟡 Medium", "tough": "🔴 Tough"}[diff]
                diff_class = {"easy": "diff-easy", "medium": "diff-medium", "tough": "diff-tough"}[diff]

                st.markdown(f"""<div class="q-card">
                    <div class="q-num">Question {q['id']} of 10</div>
                    <span class="diff-badge {diff_class}">{diff_label}</span>
                    <div class="q-text">{q['question']}</div>
                </div>""", unsafe_allow_html=True)

                opts = q["options"]
                choice = st.radio(
                    label=f"q{q['id']}",
                    options=list(opts.keys()),
                    format_func=lambda k, o=opts: f"{k}.  {o[k]}",
                    index=None,
                    label_visibility="collapsed",
                    key=f"radio_{q['id']}",
                )
                st.session_state.quiz_answers[str(q["id"])] = choice
                st.markdown("<hr style='border:none;border-top:1px solid rgba(255,255,255,0.05);margin:0.5rem 0 1.2rem'>", unsafe_allow_html=True)

            submitted = st.form_submit_button("✅ Submit Quiz", use_container_width=True)
            if submitted:
                unanswered = [q["id"] for q in questions if not st.session_state.quiz_answers.get(str(q["id"]))]
                if unanswered:
                    st.warning(f"Please answer all questions. Unanswered: Q{', Q'.join(map(str, unanswered))}")
                else:
                    st.session_state.quiz_submitted = True
                    st.rerun()

        col_x, col_y, col_z = st.columns([1, 2, 1])
        with col_y:
            if st.button("🔄 Regenerate Quiz", use_container_width=True):
                st.session_state.quiz_questions = []
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.rerun()

    # ── Results ───────────────────────────────────────────────────────────────
    else:
        questions = st.session_state.quiz_questions
        answers = st.session_state.quiz_answers

        correct_ids, wrong_ids = [], []
        for q in questions:
            if answers.get(str(q["id"])) == q["correct"]:
                correct_ids.append(q["id"])
            else:
                wrong_ids.append(q["id"])

        score = len(correct_ids)
        pct = int(score / len(questions) * 100)

        # Score breakdown by difficulty
        easy_qs = [q for q in questions if q["difficulty"] == "easy"]
        med_qs  = [q for q in questions if q["difficulty"] == "medium"]
        tough_qs = [q for q in questions if q["difficulty"] == "tough"]
        easy_score  = sum(1 for q in easy_qs  if q["id"] in correct_ids)
        med_score   = sum(1 for q in med_qs   if q["id"] in correct_ids)
        tough_score = sum(1 for q in tough_qs if q["id"] in correct_ids)

        grade = "🏆 Excellent!" if pct >= 80 else "📈 Good effort!" if pct >= 50 else "📚 Keep studying!"

        st.markdown(f"""
        <div class="score-card">
            <div class="score-num">{score}/10</div>
            <div class="score-label">{grade} &nbsp;·&nbsp; {pct}%</div>
            <div class="score-breakdown">
                <div class="score-seg">
                    <div class="score-seg-num" style="color:#6ee7b7;">{easy_score}/4</div>
                    <div class="score-seg-lbl">Easy</div>
                </div>
                <div class="score-seg">
                    <div class="score-seg-num" style="color:#fcd34d;">{med_score}/4</div>
                    <div class="score-seg-lbl">Medium</div>
                </div>
                <div class="score-seg">
                    <div class="score-seg-num" style="color:#fca5a5;">{tough_score}/2</div>
                    <div class="score-seg-lbl">Tough</div>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)

        # ── Correct answers ───────────────────────────────────────────────────
        if correct_ids:
            st.markdown("### ✅ Correct Answers")
            for q in questions:
                if q["id"] not in correct_ids:
                    continue
                your_ans = answers.get(str(q["id"]), "—")
                st.markdown(f"""
                <div class="result-correct">
                    <div class="result-q"><span class="result-icon">✅</span> Q{q['id']}. {q['question']}</div>
                    <div class="result-answer">Your answer: <strong>{your_ans}. {q['options'].get(your_ans,'')}</strong></div>
                    <div class="result-exp">💡 {q.get('explanation','')}</div>
                    <div class="result-ref">📄 {q.get('source_doc','')} · Page {q.get('source_page','')}</div>
                </div>""", unsafe_allow_html=True)

        # ── Wrong answers ─────────────────────────────────────────────────────
        if wrong_ids:
            st.markdown("### ❌ Wrong Answers")
            for q in questions:
                if q["id"] not in wrong_ids:
                    continue
                your_ans = answers.get(str(q["id"]), "—")
                correct_key = q["correct"]
                st.markdown(f"""
                <div class="result-wrong">
                    <div class="result-q"><span class="result-icon">❌</span> Q{q['id']}. {q['question']}</div>
                    <div class="result-answer" style="color:rgba(252,165,165,0.8);">Your answer: {your_ans}. {q['options'].get(your_ans,'Not answered')}</div>
                    <div class="result-answer" style="color:rgba(110,231,183,0.8);">Correct answer: {correct_key}. {q['options'].get(correct_key,'')}</div>
                    <div class="result-exp">💡 {q.get('explanation','')}</div>
                    <div class="result-ref">📄 {q.get('source_doc','')} · Page {q.get('source_page','')}</div>
                </div>""", unsafe_allow_html=True)

        # Retake / new quiz buttons
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 New Quiz", use_container_width=True):
                st.session_state.quiz_questions = []
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.rerun()
        with col2:
            if st.button("💬 Back to Chat", use_container_width=True):
                st.session_state.page = "chat"
                st.rerun()
