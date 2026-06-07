import os
import json
import random
import re
from groq import Groq

client = None

def get_client() -> Groq:
    global client
    if client is None:
        client = Groq(api_key=os.environ["GROQ_API_KEY"])
    return client


QUIZ_PROMPT = """You are a quiz maker. Generate exactly 10 MCQ questions from the excerpts below.

- Questions 1-4: EASY
- Questions 5-8: MEDIUM  
- Questions 9-10: TOUGH

Each question needs: id (number), difficulty (easy/medium/tough), question (string), options (object with keys A B C D), correct (A or B or C or D), explanation (string), source_doc (string), source_page (number).

Return ONLY a JSON array starting with [ and ending with ]. No markdown, no backticks, no extra text whatsoever.

Document excerpts:
{context}
"""


def parse_quiz_response(raw: str) -> list:
    """Try every possible way to extract a list of question dicts."""

    # 1. Strip whitespace
    text = raw.strip()

    # 2. Remove all markdown code fences
    text = re.sub(r"```[a-z]*", "", text).strip("`").strip()

    # 3. Find outermost [ ... ] array
    start = text.find("[")
    end = text.rfind("]")
    if start != -1 and end != -1 and end > start:
        candidate = text[start:end+1]
        # Fix trailing commas before ] or }
        candidate = re.sub(r",\s*([\]}])", r"\1", candidate)
        try:
            result = json.loads(candidate)
            if isinstance(result, list):
                return result
        except Exception:
            pass

    # 4. Maybe it's wrapped in an object like {"questions": [...]}
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        candidate = text[start:end+1]
        candidate = re.sub(r",\s*([\]}])", r"\1", candidate)
        try:
            obj = json.loads(candidate)
            if isinstance(obj, dict):
                # Look for any key whose value is a list
                for v in obj.values():
                    if isinstance(v, list) and len(v) > 0:
                        return v
        except Exception:
            pass

    # 5. Extract individual question objects one by one with regex
    pattern = r'\{[^{}]*"question"[^{}]*\}'
    matches = re.findall(pattern, text, re.DOTALL)
    questions = []
    for m in matches:
        m = re.sub(r",\s*([\]}])", r"\1", m)
        try:
            questions.append(json.loads(m))
        except Exception:
            pass
    if questions:
        return questions

    raise ValueError(
        f"Could not extract quiz questions from model response.\n"
        f"First 400 chars of raw response:\n{raw[:400]}"
    )


def generate_quiz(chunks: list[dict]) -> list[dict]:
    # Sample chunks spread across document for coverage
    if len(chunks) <= 20:
        selected = chunks[:]
    else:
        step = len(chunks) // 20
        selected = chunks[::step][:20]
        extras = random.sample(chunks, min(5, len(chunks)))
        seen = {c["text"][:50] for c in selected}
        for c in extras:
            if c["text"][:50] not in seen:
                selected.append(c)
                seen.add(c["text"][:50])

    context_parts = []
    for i, chunk in enumerate(selected[:25]):
        context_parts.append(
            f"[Excerpt {i+1}] Source: {chunk['source']}, Page {chunk['page']}\n{chunk['text']}"
        )
    context = "\n\n---\n\n".join(context_parts)

    response = get_client().chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a JSON-only quiz generator. "
                    "Your entire response must be a single valid JSON array. "
                    "Do not include any text, explanation, or markdown outside the JSON array. "
                    "Start your response with [ and end with ]."
                )
            },
            {"role": "user", "content": QUIZ_PROMPT.format(context=context)}
        ],
        temperature=0.3,
        max_tokens=4000,
    )

    raw = response.choices[0].message.content
    questions = parse_quiz_response(raw)

    # Validate, fix, and filter
    valid = []
    for i, q in enumerate(questions):
        if not isinstance(q, dict):
            continue
        if not all(k in q for k in ("question", "options", "correct")):
            continue

        # Force correct difficulty and id
        q["id"] = i + 1
        if i < 4:
            q["difficulty"] = "easy"
        elif i < 8:
            q["difficulty"] = "medium"
        else:
            q["difficulty"] = "tough"

        # Defaults for optional fields
        q.setdefault("explanation", "Refer to the source document for details.")
        q.setdefault("source_doc", chunks[0]["source"] if chunks else "document.pdf")
        q.setdefault("source_page", 1)

        # Ensure options is a dict with A/B/C/D
        if not isinstance(q.get("options"), dict):
            continue

        valid.append(q)

    if len(valid) < 5:
        raise ValueError(
            f"Only {len(valid)} valid questions extracted. "
            "Try clicking Generate Quiz again."
        )

    return valid[:10]
