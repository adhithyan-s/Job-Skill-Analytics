from src.utils.chunking import chunk_text

def test_chunking_basic():
    text = "A" * 1200
    chunks = chunk_text(text, chunk_size=500, overlap=100)

    assert len(chunks) == 3  # should produce 3 chunks
    assert chunks[0].startswith("A")
    assert len(chunks[0]) <= 500