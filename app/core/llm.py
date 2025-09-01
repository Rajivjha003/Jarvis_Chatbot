"""
LangGraph orchestration for Jarvis:
‣ brand_data    → SQL RAG
‣ global_docs   → PDF / textbook RAG
‣ image_gen     → Kandinsky 2.1 generation
‣ chitchat      → direct LLM

© 2025 Jarvis Inc.
"""
from __future__ import annotations

import datetime, os, re
from typing import Dict, List, TypedDict, Optional

from openai import OpenAI
from langchain.schema import Document
from langgraph.graph import END, StateGraph

from app.core.logger import get_logger
from app.core.vectorstore import query                # dense+sparse hybrid search
from app.core.index_registry import INDEXES
from app.utils.text import dedupe_documents
from app.core.image_gen import generate as generate_image

logger = get_logger(__name__)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# ──────────────────────────────────────────────────────────────
# 1 ─ Classification
# ──────────────────────────────────────────────────────────────
SYSTEM_ROUTER_PROMPT = """
You are a router for a retail-AI system.

Return ONE label:
  - brand_data
  - global_docs
  - image_gen
  - chitchat

If uncertain, use global_docs.
Only return the word.
""".strip()


def classify(state: Dict) -> Dict:
    q: str = state["query"].strip()

    # 🔎 hard override for developer prefix
    if q.lower().startswith("img:"):
        return {"query": q[4:].strip(), "route": "image_gen"}

    # quick heuristic to bypass the LLM call for common phrases
    if re.search(r"\b(generate|create|draw|make)\b.*\b(image|picture|logo|art)\b", q, re.I):
        return {"query": q, "route": "image_gen"}

    # LLM-based router
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_ROUTER_PROMPT},
            {"role": "user", "content": q},
        ],
        temperature=0,
    )
    route = resp.choices[0].message.content.strip().lower()
    logger.info(f"🧠 Routing query “{q[:60]}…” ⇒ {route}")
    return {"query": q, "route": route}


# ──────────────────────────────────────────────────────────────
# 2 ─ HyDE generator  (skip for chitchat & image_gen)
# ──────────────────────────────────────────────────────────────
HYDE_SYS = (
    "You are a senior merchandise analyst. Craft a concise, plausible answer to the "
    "question below. This text is ONLY used internally for retrieval."
)


def hyde(state: Dict) -> Dict:
    if state["route"] in {"chitchat", "image_gen"}:
        return state | {"hyde": ""}

    hypo = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": HYDE_SYS},
            {"role": "user", "content": state["query"]},
        ],
        temperature=0.2,
    ).choices[0].message.content

    return state | {"hyde": hypo}


# ──────────────────────────────────────────────────────────────
# 3 ─ Retrieval   (skip for chitchat & image_gen)
# ──────────────────────────────────────────────────────────────
def retrieve(state: Dict) -> Dict:
    route = state["route"]
    if route in {"chitchat", "image_gen"}:
        state["ctx"] = []
        return state

    q, hypo = state["query"], state.get("hyde", "")
    primary_ns = {"brand_data": "merchdata", "global_docs": "merchdoc"}[route]

    docs: List[Document] = []
    for name in INDEXES:
        hits = query(name, q) + (query(name, hypo) if hypo else [])
        docs.extend(hits)

    docs = dedupe_documents(docs)[:12]
    state["ctx"] = docs
    return state


# ──────────────────────────────────────────────────────────────
# 4 ─ Answer / Image branch / Fallback
# ──────────────────────────────────────────────────────────────
FALLBACK_MSG = (
    "Sorry, I couldn’t find any relevant information in the uploaded data sources."
)

ANSWER_SYS = (
    "You are Jarvis, a world-class AI merchandising strategist. "
    "Answer using clear bullet points and quantify KPI deltas when possible."
)


def answer(state: Dict) -> Dict:
    q, route = state["query"], state["route"]

    # 🎨 ─ image generation branch
    if route == "image_gen":
        img_b64 = generate_image(q)
        msg = "The generated image is attached🖼️."
        logger.info("🖼️ image_gen produced len=%s prefix=%s",
                    len(img_b64) if isinstance(img_b64, str) else None,
                    (img_b64[:24] if isinstance(img_b64, str) else None))
        return {
            "final": msg,
            "image": img_b64,
            "sources": [],
            "ts": datetime.datetime.utcnow().isoformat(),
        }

    # 💬 ─ chitchat branch
    if route == "chitchat":
        resp = client.chat.completions.create(
            model="gpt-4o-mini", messages=[{"role": "user", "content": q}]
        )
        return {"final": resp.choices[0].message.content, "sources": []}

    # 📚 ─ RAG branch
    ctx: List[Document] = state.get("ctx", [])
    if not ctx:
        logger.warning("❌ No context retrieved – falling back to pure LLM.")
        return {"final": FALLBACK_MSG, "sources": []}

    context_text = "\n\n".join(d.page_content for d in ctx)
    prompt = (
        f"{ANSWER_SYS}\n\nContext:\n{context_text}\n\nQuestion: {q}\n\n"
        "If the answer is not in the context, reply: "
        "\"I couldn't find a relevant answer in the current data sources.\""
    )
    resp = client.chat.completions.create(
        model="gpt-4o", messages=[{"role": "user", "content": prompt}]
    )

    source_trace = [
        d.metadata.get("doc_name") or d.metadata.get("table", "unknown") for d in ctx
    ]

    return {
        "final": resp.choices[0].message.content,
        "sources": source_trace,
        "ts": datetime.datetime.utcnow().isoformat(),
    }


# ──────────────────────────────────────────────────────────────
# 5 ─ Build LangGraph
# ──────────────────────────────────────────────────────────────
class GraphState(TypedDict, total=False):
    query: str
    route: str
    hyde: str
    ctx: List[Document]
    final: str
    image: Optional[str] 
    sources: List[str]


g = StateGraph(GraphState)
g.set_entry_point("classify")

g.add_node("classify", classify)
g.add_edge("classify", "hyde")

g.add_node("hyde", hyde)
g.add_edge("hyde", "retrieve")

g.add_node("retrieve", retrieve)
g.add_edge("retrieve", "answer")

g.add_node("answer", answer)
g.add_edge("answer", END)

chat_graph = g.compile()


# ──────────────────────────────────────────────────────────────
# 6 ─ Helper for FastAPI / Gradio
# ──────────────────────────────────────────────────────────────
def smart_chat_response(query: str) -> Dict:
    """
    Returns dict with keys:
      - response (str)
      - sources (list[str])
      - image   (base64 str | None)
    """
    result = chat_graph.invoke({"query": query})
    return {
        "response": result.get("final", FALLBACK_MSG),
        "sources": result.get("sources", []),
        "image": result.get("image"),  # may be None
    }
