import json
import pickle
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer

# =====================================================
# LOAD EMBEDDING MODEL (same as rag_chatbot.py)
# =====================================================

embedding_model = SentenceTransformer(
    "BAAI/bge-large-en-v1.5"
)

# Warmup
embedding_model.encode(["hello"])

# =====================================================
# LOAD JSON DATASET
# =====================================================

with open("zepto_dataset.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# =====================================================
# BUILD CHUNKS
# =====================================================

documents = []

for section in data["sections"]:

    section_title = section.get("section_title", "")

    for item in section.get("content", []):

        heading = item.get("heading", "")
        paragraph = item.get("paragraph", "")

        # Build a readable chunk that includes section/heading
        # context so retrieval and the LLM both understand
        # what this chunk is about.
        chunk_text = (
            f"Section: {section_title}\n"
            f"Heading: {heading}\n\n"
            f"{paragraph}"
        )

        documents.append({
            "chunk": chunk_text,
            "section_id": section.get("section_id", ""),
            "content_id": item.get("content_id", ""),
            "heading": heading,
            "section_title": section_title
        })

print("Total Chunks Created:", len(documents))

# =====================================================
# GENERATE EMBEDDINGS
# =====================================================

texts = [doc["chunk"] for doc in documents]

embeddings = embedding_model.encode(
    texts,
    normalize_embeddings=True,
    show_progress_bar=True
)

embeddings = np.array(embeddings).astype("float32")

print("Embeddings Shape:", embeddings.shape)

# =====================================================
# BUILD FAISS INDEX
# =====================================================

dimension = embeddings.shape[1]

index = faiss.IndexFlatIP(dimension)
index.add(embeddings)

print("Total Vectors in Index:", index.ntotal)

# =====================================================
# SAVE INDEX AND METADATA
# =====================================================

faiss.write_index(index, "faiss_index.bin")

with open("metadata.pkl", "wb") as f:
    pickle.dump(documents, f)

print("FAISS index and metadata saved successfully.")