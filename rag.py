import faiss
import numpy as np

class RAG:

    def __init__(self):

        self.index = None
        self.chunks = []

    def build_index(
        self,
        chunks,
        embeddings
    ):

        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatL2(
            dimension
        )

        self.index.add(
            embeddings.astype("float32")
        )

        self.chunks = chunks

    def search(
        self,
        query_embedding,
        top_k=3
    ):

        distances, indices = self.index.search(
            query_embedding.astype("float32"),
            top_k
        )

        results = []

        for idx in indices[0]:
            results.append(
                self.chunks[idx]
            )

        return results