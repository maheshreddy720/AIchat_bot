import os
import json
import time
import faiss
import numpy as np

from dotenv import load_dotenv
from openai import OpenAI
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Load API Key
load_dotenv(r"C:\Users\uma36\OneDrive\Documents\chatbot\apikey.env")

key = os.getenv("NVIDIA_API_KEY")

# NVIDIA Client
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=key
)

# Load JSON Dataset
with open("zepto_dataset.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Semantic Chunking
splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)

documents = []

for section in data["sections"]:
    for item in section["content"]:

        chunks = splitter.split_text(
            item["paragraph"]
        )

        for chunk in chunks:

            documents.append({
                "text": chunk,
                "section": section["section_title"],
                "topic": item["metadata"]["topic"],
                "subtopic": item["metadata"]["subtopic"]
            })

print("Total Chunks:", len(documents))

# Embedding Model
embedding_model = SentenceTransformer(
    "BAAI/bge-small-en-v1.5"
)

# Create Embeddings
texts = [doc["text"] for doc in documents]

embeddings = embedding_model.encode(
    texts,
    show_progress_bar=True
)

# Create FAISS Index
dimension = embeddings.shape[1]

index = faiss.IndexFlatL2(dimension)

index.add(
    np.array(embeddings).astype("float32")
)

print("Vectors stored:", index.ntotal)

# Warmup Embedding Model
embedding_model.encode(["hello"])


def search_documents(query, top_k=3):

    query_embedding = embedding_model.encode([query])

    distances, indices = index.search(
        np.array(query_embedding).astype("float32"),
        top_k
    )

    results = []

    for idx in indices[0]:
        results.append(documents[idx])

    return results


def rag_chat(query):

    results = search_documents(query)

    if not results:
        return (
            "I could not find that information in the knowledge base."
        )

    context = "\n".join(
        [
            f"Section: {r['section']}\n"
            f"Topic: {r['topic']}\n"
            f"Subtopic: {r['subtopic']}\n"
            f"Content: {r['text']}"
            for r in results
        ]
    )

    prompt = f"""
You are Zepto AI Assistant.

Rules:
- Answer like a customer support agent.
- Use only the provided context.
- Never invent information.
- Keep responses short.
- Use simple language.
- Maximum 4 lines.
- Use bullet points for policies.
- If information is unavailable, say:
  "I could not find that information in the knowledge base."
- If personal account details are requested, say:
  "I don't have access to your personal account information."

Context:
{context}

Customer Question:
{query}

Assistant Response:
"""

    try:

        start = time.time()

        response = client.chat.completions.create(
            model="meta/llama-3.1-8b-instruct",
            max_tokens=150,
            temperature=0.3,
            messages=[
                {
                    "role": "system",
                    "content": """
You are Zepto AI Assistant.

Always:
- Keep responses short.
- Use simple language.
- Maximum 4 lines.
- Answer only from context.
"""
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        print(
            "Response Time:",
            round(time.time() - start, 2),
            "seconds"
        )

        return response.choices[0].message.content

    except Exception as e:

        print("Error:", e)

        return (
            "⚠️ Sorry, the AI service is temporarily unavailable. "
            "Please try again later."
        )