<div align="center">

# 🧠 AskMyPDF

### Chat with your documents. Get cited answers. Test your knowledge.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![FAISS](https://img.shields.io/badge/FAISS-Vector_DB-0078D4?style=for-the-badge&logo=meta&logoColor=white)](https://github.com/facebookresearch/faiss)
[![Groq](https://img.shields.io/badge/Groq-LLM_Inference-F55036?style=for-the-badge&logo=groq&logoColor=white)](https://groq.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

[Features](#-features) • [Demo](#-demo) • [Tech Stack](#-tech-stack) • [Setup](#-setup) • [How It Works](#-how-it-works) • [Project Structure](#-project-structure)

</div>

---

## 📌 Overview

**AskMyPDF** is a production-style **Retrieval-Augmented Generation (RAG)** application that lets you upload PDF documents and interact with them through natural language. Every answer is grounded in your documents and comes with **exact page citations** — no hallucinations.

Built as a portfolio project demonstrating end-to-end AI system design: from document ingestion and vector search to LLM-powered generation and an interactive quiz engine.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 **Multi-PDF Upload** | Upload and index multiple PDFs simultaneously |
| 💬 **Grounded Q&A** | Ask questions, get answers sourced strictly from your documents |
| 📎 **Page Citations** | Every answer references the exact document and page number |
| 🧠 **Conversational Memory** | Follow-up questions work naturally across turns |
| 🧪 **Quiz Generator** | Auto-generates 10 MCQs (4 Easy · 4 Medium · 2 Tough) from your PDFs |
| ✅ **Result Breakdown** | Score card with correct/wrong answers, explanations, and source references |
| ➕ **Incremental Indexing** | Add more PDFs to an existing session without losing context |

---

## 🎬 Demo

> Upload a PDF → Ask a question → Get a cited answer

```
User: What is the main contribution of this paper?

AskMyPDF: The paper introduces a novel attention mechanism that reduces
         computational complexity from O(n²) to O(n log n)...

         📄 Source: attention_paper.pdf · Page 3
```

> Switch to Quiz mode → Generate → Answer → See results with references

---

## 🛠 Tech Stack

### Core Pipeline

```
PDF Upload
    ↓
PyMuPDF (Text Extraction + Page Metadata)
    ↓
Chunker (500 char chunks, 50 char overlap)
    ↓
BAAI/bge-small-en-v1.5 (Sentence Embeddings)
    ↓
FAISS IndexFlatIP (Vector Store — Cosine Similarity)
    ↓
Top-5 Chunk Retrieval
    ↓
Groq API — Llama 3.3 70B (Grounded Generation)
    ↓
Answer + Page Citations
```

### Libraries & Tools

| Category | Tool | Purpose |
|---|---|---|
| **UI** | Streamlit | Web interface |
| **PDF Parsing** | PyMuPDF (fitz) | Text extraction with page metadata |
| **Embeddings** | sentence-transformers | BAAI/bge-small-en-v1.5 dense vectors |
| **Vector Store** | FAISS (faiss-cpu) | Similarity search over chunk embeddings |
| **LLM** | Groq — Llama 3.3 70B | Fast, free inference for Q&A and quiz generation |
| **Memory** | Session state (sliding window) | Multi-turn conversational context |
| **Env Management** | python-dotenv | API key handling |

---

## ⚙️ Setup

### Prerequisites
- Python 3.10+
- A free Groq API key → [console.groq.com](https://console.groq.com) (no credit card needed)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/askmypdf.git
cd askmypdf

# 2. Create and activate virtual environment
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your Groq API key
echo "GROQ_API_KEY=gsk_your_key_here" > .env

# 5. Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`

### First Run Note
The BGE embedding model (~130MB) downloads automatically on first run. This takes 2–3 minutes once — after that it's cached locally.

---

## 🔍 How It Works

### 1. Document Ingestion
When you upload a PDF, `pdf_loader.py` uses **PyMuPDF** to extract text page by page. Each page is split into ~500 character chunks with 50 character overlap to preserve context at boundaries. Every chunk stores its **source filename** and **page number** as metadata.

### 2. Vector Indexing
`vector_store.py` encodes all chunks using **BAAI/bge-small-en-v1.5** — a lightweight but powerful sentence embedding model. Embeddings are L2-normalised and stored in a **FAISS IndexFlatIP** (inner product = cosine similarity with normalised vectors). The index is held in memory for the session.

### 3. Retrieval
At query time, the question is embedded with the same model. FAISS returns the **top 5 most similar chunks** using cosine similarity search.

### 4. Grounded Generation
`rag_chain.py` builds a strict prompt:
- Retrieved chunks are numbered and labelled with source + page
- System instruction: *"Answer ONLY using the provided context"*
- Last 4 conversation turns are prepended for memory
- **Groq's Llama 3.3 70B** generates the final answer in ~2–4 seconds

### 5. Quiz Generation
`quiz_generator.py` samples up to 25 diverse chunks from across the document, sends them to the LLM with a structured prompt, and parses the response into 10 MCQs. The result screen shows score breakdown by difficulty, correct answers, wrong answers, explanations, and page references.

---

## 📁 Project Structure

```
askmypdf/
├── app.py                # Streamlit UI — Chat + Quiz pages + Sidebar
├── pdf_loader.py         # PDF text extraction and chunking (PyMuPDF)
├── vector_store.py       # FAISS index build and similarity search
├── rag_chain.py          # Retrieval + Groq LLM call + citation formatting
├── quiz_generator.py     # MCQ generation with robust JSON parsing
├── requirements.txt      # Python dependencies with pinned versions
├── .env                  # API key (not committed to Git)
└── README.md
```

---

## 💡 Key Design Decisions

**Why FAISS over a hosted vector DB?**
Zero infrastructure cost, zero latency, works offline. For a single-user local app with hundreds of PDFs, FAISS is more than sufficient.

**Why Groq over OpenAI?**
Groq's free tier offers Llama 3.3 70B at ~500 tokens/second — faster than GPT-4o and completely free for personal projects.

**Why BGE embeddings?**
BAAI/bge-small-en-v1.5 consistently ranks top on the MTEB benchmark for its size class. Much better retrieval quality than generic sentence-transformers models at minimal compute cost.

**Why strict grounding?**
The system prompt explicitly forbids the LLM from using prior knowledge. This ensures every answer is traceable to an uploaded document — critical for research and study use cases.

---

## 🚀 Skills Demonstrated

- **Retrieval-Augmented Generation (RAG)** — end-to-end pipeline design
- **Vector Databases** — FAISS indexing, cosine similarity search
- **NLP & Embeddings** — sentence-transformers, semantic chunking
- **LLM Integration** — Groq API, prompt engineering, grounding constraints
- **AI System Design** — modular architecture, separation of concerns
- **Full-Stack AI** — from PDF bytes to interactive web UI
- **Streamlit** — multi-page app, session state management, custom CSS

---

## 📄 License

MIT License — feel free to use, modify, and build on this project.

---

<div align="center">
Built with ❤️ using Python · Streamlit · FAISS · Groq
</div>
