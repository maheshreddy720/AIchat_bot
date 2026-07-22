import os
import pickle
import time
import faiss
import numpy as np

from dotenv import load_dotenv
from openai import OpenAI
from sentence_transformers import SentenceTransformer

# =====================================================
# LOAD NVIDIA API KEY
# =====================================================

load_dotenv("apikey.env")
api_key = os.getenv("NVIDIA_API_KEY")

# =====================================================
# NVIDIA CLIENT
# =====================================================

client = OpenAI(
    api_key=api_key,
    base_url="https://integrate.api.nvidia.com/v1"
)

# =====================================================
# LOAD EMBEDDING MODEL
# =====================================================

embedding_model = SentenceTransformer(
    "BAAI/bge-large-en-v1.5"
)

# Warmup
embedding_model.encode(["hello"])

# =====================================================
# LOAD FAISS INDEX & METADATA
# =====================================================

index = faiss.read_index("faiss_index.bin")
print("FAISS Loaded Successfully")
print("Total Vectors:", index.ntotal)

with open("metadata.pkl", "rb") as f:
    documents = pickle.load(f)

print("Metadata Loaded Successfully")
print("Total Documents:", len(documents))

# =====================================================
# CONFIG
# =====================================================

# Set to 0.45, a tighter threshold suited to small,
# domain-specific datasets. Tune using the debug scores
# printed in retrieve_chunks if you're still seeing gaps.
SIMILARITY_THRESHOLD = 0.45

GREETINGS = [
    "hi",
    "hello",
    "hey",
    "good morning",
    "good afternoon",
    "good evening"
]


# =====================================================
# RETRIEVAL
# =====================================================

def retrieve_chunks(query, top_k=6, threshold=SIMILARITY_THRESHOLD, debug=True):

    query_embedding = embedding_model.encode(
        [query],
        normalize_embeddings=True
    )

    scores, indices = index.search(
        np.array(query_embedding).astype("float32"),
        top_k
    )

    if debug:
        print("\n----- RAW RETRIEVAL SCORES -----")
        for score, idx in zip(scores[0], indices[0]):
            print(f"idx={idx}  score={score:.4f}")
        print("---------------------------------\n")

    retrieved_chunks = []

    for score, idx in zip(scores[0], indices[0]):

        # Ignore weak matches
        if score < threshold:
            continue

        if idx < 0:
            continue

        doc = documents[idx]

        if isinstance(doc, dict):

            if "chunk" in doc:
                retrieved_chunks.append(doc["chunk"])

            elif "text" in doc:
                retrieved_chunks.append(doc["text"])

        elif isinstance(doc, str):
            retrieved_chunks.append(doc)

    # Remove duplicates
    retrieved_chunks = list(dict.fromkeys(retrieved_chunks))

    return retrieved_chunks

# =====================================================
# RAG CHAT
# =====================================================

def rag_chat(question):

    # =====================================================
    # GREETINGS
    # =====================================================

    if question.lower().strip() in GREETINGS:
        return (
            "Hello! I am Zepto AI Assistant. "
            "How can I help you today?"
        )

    # =====================================================
    # RETRIEVE CONTEXT
    # =====================================================

    retrieved_chunks = retrieve_chunks(
        question,
        top_k=6
    )

    print("Retrieved Chunks:", len(retrieved_chunks))

    context = "\n\n".join(retrieved_chunks)

    # =====================================================
    # NO CONTEXT FOUND
    # =====================================================

    if not retrieved_chunks:
        return (
            "I could not find relevant information for your question "
            "in the Zepto knowledge base."
        )

    # =====================================================
    # DEBUG RETRIEVAL
    # =====================================================

    print("\n===== RETRIEVED CHUNKS =====")

    for i, chunk in enumerate(retrieved_chunks, 1):
        print(f"\nChunk {i}")
        print(chunk[:500])

    print("\n============================")

    # =====================================================
    # MAIN RAG PROMPT
    # =====================================================

    prompt = f"""
You are a Senior Zepto AI Assistant.

Rules:

1. Use ONLY the provided context.

2. Do NOT invent information.

3. Do NOT use outside knowledge.

4. Answer ONLY Zepto-related questions.

5. If the answer is missing from the context,
respond exactly:

"I do not have reliable information."

6. Provide detailed and customer-friendly responses.

7. Explain answers clearly using the provided context.

8. Use bullet points for steps and procedures.

9. Include timelines, conditions, and important notes if available.

10. Maintain a professional customer-support tone.

Context:
{context}

Question:
{question}

Answer:
"""

    try:

        start = time.time()

        response = client.chat.completions.create(
            model="meta/llama-3.1-8b-instruct",
            temperature=0.0,
            max_tokens=500,
            messages=[
                {
                    "role": "system",
                    "content": """
You are a Senior Zepto AI Assistant.

Answer customer questions strictly using the provided context.

Rules:
- Use the context as the primary source of truth.
- Never invent information.
- Never hallucinate.
- Provide detailed and customer-friendly explanations.
- Use bullet points when appropriate.
- Explain procedures step-by-step when possible.
- Include timelines, conditions, and important notes if available.
- If information is missing from the context, respond exactly:
  "I do not have reliable information."
"""
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        print(
            "Generation Time:",
            round(time.time() - start, 2),
            "seconds"
        )

        answer = response.choices[0].message.content.strip()

        if not answer:
            return (
                "I could not find that information in the knowledge base."
            )

        return answer

    except Exception as e:

        print("Generation Error:", e)

        return (
            "Sorry, the AI service is temporarily unavailable."
        )


# =====================================================
# SIMPLE CLI LOOP
# =====================================================

if __name__ == "__main__":
    print("Zepto AI Assistant ready. Type 'exit' to quit.\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("exit", "quit"):
            break
        if not user_input:
            continue
        print("Bot:", rag_chat(user_input), "\n")