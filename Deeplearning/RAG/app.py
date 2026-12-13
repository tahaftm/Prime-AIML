"""
Flask backend for the NovaLearn RAG chatbot.

Reads the Chroma vector store your notebook already built (data/vector_store),
so run this file from the same folder as your notebook.

    pip install flask python-dotenv langchain-groq sentence-transformers chromadb
    python app.py
    -> open http://127.0.0.1:5000
"""

import os
import re

import chromadb
from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_file
from langchain_groq import ChatGroq
from sentence_transformers import SentenceTransformer

load_dotenv()

# ---------------- Settings (change here or in .env) ----------------
PERSIST_DIR = os.getenv("VECTOR_STORE_DIR", "data/vector_store")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "pdfs_documents")
EMBED_MODEL = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")
GROQ_MODEL = os.getenv("GROQ_MODEL", "PUT-A-MODEL-ID-HERE")  # same model you use in the notebook
TOP_K = int(os.getenv("TOP_K", "3"))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------- Load pipeline once at startup ----------------
print("Loading embedding model:", EMBED_MODEL)
embedder = SentenceTransformer(EMBED_MODEL)

client = chromadb.PersistentClient(path=PERSIST_DIR)
collection = client.get_or_create_collection(name=COLLECTION_NAME)
print(f"Collection '{COLLECTION_NAME}' has {collection.count()} chunks")
if collection.count() == 0:
    print("WARNING: collection is empty. Run your notebook's ingestion cells first, "
          "and start app.py from the notebook's folder.")

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model=GROQ_MODEL,
    temperature=0.1,
    max_tokens=1024,
)


def retrieve(query, top_k=TOP_K):
    q_emb = embedder.encode([query])[0].tolist()
    res = collection.query(query_embeddings=[q_emb], n_results=top_k)
    docs = []
    if res["documents"] and res["documents"][0]:
        for i, (doc, meta, dist) in enumerate(
            zip(res["documents"][0], res["metadatas"][0], res["distances"][0])
        ):
            meta = meta or {}
            docs.append({
                "rank": i + 1,
                "text": doc,
                "source": os.path.basename(str(meta.get("source", "unknown"))),
                "page": meta.get("page_label", meta.get("page")),
                "score": round(1 - dist, 3),
            })
    return docs


def answer(query, history):
    docs = retrieve(query)
    context = "\n\n".join(d["text"] for d in docs)

    # last few turns so follow-up questions make sense
    convo = "\n".join(f"{m['role'].title()}: {m['content']}" for m in history[-6:])

    prompt = (
        "You are a helpful assistant. Answer the question using the context below. "
        "If the context does not contain the answer, say you don't know.\n\n"
        f"Context:\n{context}\n\n"
        f"Conversation so far:\n{convo}\n\n"
        f"Question: {query}\nAnswer:"
    )
    text = llm.invoke(prompt).content
    # some models (e.g. Qwen, DeepSeek) emit <think>...</think> reasoning; hide it
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    return text, docs


# ---------------- Flask ----------------
app = Flask(__name__)


@app.route("/")
def home():
    return send_file(os.path.join(BASE_DIR, "index.html"))


@app.route("/api/health")
def health():
    return jsonify(status="ok", chunks=collection.count(), model=GROQ_MODEL)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    query = (data.get("message") or "").strip()
    history = data.get("history") or []
    if not query:
        return jsonify(error="Empty message"), 400
    try:
        text, sources = answer(query, history)
        return jsonify(answer=text, sources=sources)
    except Exception as e:  # show the real error in the UI instead of a blank 500
        return jsonify(error=str(e)), 500


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False, port=5000)
