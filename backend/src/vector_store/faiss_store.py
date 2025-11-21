import faiss
import numpy as np
from typing import List, Tuple

class FaissVectorStore:
    """
    A simple wrapper around FAISS for storing and searching embeddings.
    """

    def __init__(self, dim: int):
         """
        dim: dimension of the embedding vectors (e.g., 768, 1024, etc.)
        """
         self.dim = dim
         self.index = faiss.IndexFlatL2(dim)
         self.text_chunks = []  # keep reference to original text

    def add(self, vectors: List[List[float]], chunks: List[str]):
         """
        Add vectors + corresponding text pieces.

        vectors: list of embedding vectors
        chunks: list of text strings mapped to vectors
        """
         np_vectors = np.array(vectors).astype("float32")

         self.index.add(np_vectors)
         self.text_chunks.extend(chunks)

    def search(self, query_vector: List[float], k: int=5) -> List[Tuple[str, float]]:
        """
        Search the top-k most similar items.

        Returns list of (text_chunk, distance)
        """

        query_np = np.array([query_vector]).astype("float32")

        distance, indices = self.index.search(query_np, k)

        results = []
        for idx, dist in zip(indices[0], distance[0]):
             if idx == -1:
                  continue
             results.append((self.text_chunks[idx], float(dist)))

        return results
    
    def save(self, path: str):
        """
        Save FAISS index to disk.
        """
        faiss.write_index(self.index, path)

    def load(self, path: str):
        """
        Load FAISS index from disk.
        """
        self.index = faiss.read_index(path)