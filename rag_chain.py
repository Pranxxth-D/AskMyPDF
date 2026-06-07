import os
from groq import Groq
from vector_store import search
import faiss

client = None


def get_client() -> Groq:
    global client
    if client is None:
        client = Groq(api_key=os.environ["GROQ_API_KEY"])
    return client


SYSTEM_PROMPT = """You are a helpful assistant that answers questions based on uploaded PDF documents.

Rules:
- Answer ONLY using the provided context.
- If the answer is not in the context, say: "I couldn't find this in the uploaded documents."
- Always mention which document and page your answer comes from.
- Be concise and clear.
"""


def answer(
    query: str,
    index: faiss.Index,
    chunks: list[dict],
    chat_history: list[dict],
    top_k: int = 5,
) -> tuple[str, list[dict]]:
    """
    Retrieve relevant chunks and generate a grounded answer.
    Returns (answer_text, source_chunks_used).
    """
    # Retrieve
    relevant = search(query, index, chunks, top_k=top_k)

    if not relevant:
        return "No relevant content found in the uploaded documents.", []

    # Build context string
    context_parts = []
    for i, chunk in enumerate(relevant):
        context_parts.append(
            f"[{i+1}] Source: {chunk['source']}, Page {chunk['page']}\n{chunk['text']}"
        )
    context = "\n\n".join(context_parts)

    # Build messages
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Add last 4 turns of history for memory
    for turn in chat_history[-4:]:
        messages.append(turn)

    messages.append({
        "role": "user",
        "content": f"Context from documents:\n\n{context}\n\nQuestion: {query}"
    })

    # Call Groq (Llama 3.3 70B — free and excellent)
    response = get_client().chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.2,
        max_tokens=1024,
    )

    answer_text = response.choices[0].message.content
    return answer_text, relevant
