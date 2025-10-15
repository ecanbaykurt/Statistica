from typing import List, Dict, Any
import os

from transformers import AutoTokenizer, AutoModel


class HFEmbedder:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> None:
        # Lazy import of sentence-transformers to avoid heavy deps on cold start
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name)

    def embed(self, texts: List[str]) -> List[List[float]]:
        return [vec.tolist() for vec in self.model.encode(texts, convert_to_numpy=True)]


def extract_text_from_pdf(path: str) -> str:
    from pdfminer.high_level import extract_text

    return extract_text(path)
