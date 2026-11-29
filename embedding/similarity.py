import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    if a.shape != b.shape:
        raise ValueError("Vectors must have the same shape.")

    denominator = np.linalg.norm(a) * np.linalg.norm(b)
    if denominator == 0:
        raise ValueError("Cosine similarity is undefined for a zero vector.")

    return float(np.dot(a, b) / denominator)


def main() -> None:
    model = SentenceTransformer(MODEL_NAME)

    first_text = "There are 24 paid leaves"
    second_text = "Cat is a wild animal"
    first_embedding, second_embedding = model.encode([first_text, second_text])

    print(f"Model: {MODEL_NAME} (embedding dimension: {first_embedding.shape[0]})")
    print(f"Cosine similarity: {cosine_similarity(first_embedding, second_embedding):.4f}")


if __name__ == "__main__":
    main()
