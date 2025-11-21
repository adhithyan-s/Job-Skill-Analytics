def chunk_text(text: str, chunk_size: int=500, overlap: int=100):
    """
    Splits long text into overlapping chunks.
    :param text: Raw extracted text.
    :param chunk_size: Max size of each chunk.
    :param overlap: Number of characters that overlap between chunks.
    """

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end =  start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start = end - overlap   # move start back by overlap

        if start < 0:
            start = 0

    return chunks