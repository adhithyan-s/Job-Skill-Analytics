from src.llm.embedding import embed_with_gemini
import numpy as np

def test_gemini_embedding():
    vec = embed_with_gemini("Hello world")
    assert isinstance(vec, list)
    assert len(vec[0]) > 0

