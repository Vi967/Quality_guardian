from sentence_transformers import SentenceTransformer

# Lightweight semantic model
model = SentenceTransformer("all-MiniLM-L6-v2")

def embed(texts):
    return model.encode(texts, normalize_embeddings=True)
