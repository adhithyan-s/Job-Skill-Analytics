import os
import sys
from typing import List

# Load env early
from src.config.load_env import load_dotenv
load_dotenv()

from src.llm.embedding import embed_with_gemini
from src.utils.chunking import chunk_text
from src.utils.pdf_reader import extract_text_from_pdf
from src.vector_store.faiss_store import FaissVectorStore
from src.utils.similarity_utils import (
    distance_to_similarity,
    sort_by_weighted_score,
    weighted_score
)

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============ RESOURCE FOLDERS ============= #
RESOURCES_DIR = os.path.join("src", "resources")
RESUME_DIR = os.path.join(RESOURCES_DIR, "resumes")
INDEX_DIR = os.path.join(RESOURCES_DIR, "indexes")
# =========================================== #

EMBED_DIM = 768
CHUNK_SIZE = 500
OVERLAP = 100
PDF_PATH = "src/resources/resumes/Adhithyan-CV-updated.pdf"


def get_index_path(pdf_path: str) -> str:
    """
    From: src/resources/resumes/adhi_resume.pdf
    To:   src/resources/indexes/adhi_resume.index
    """
    pdf_name = os.path.basename(pdf_path).replace(".pdf", "")
    return os.path.join(INDEX_DIR, pdf_name + ".index")


def build_index_from_pdf(
        pdf_path: str,
        chunk_size: int = CHUNK_SIZE,
        overlap: int = OVERLAP) -> FaissVectorStore:
    """Load FAISS index if exists; else create a new one."""

    index_path = get_index_path(pdf_path)

    # If index already exists, load it
    if os.path.exists(index_path):
        store = FaissVectorStore(EMBED_DIM)
        store.load(index_path)
        logger.info(f"Loaded existing FAISS index from {index_path}")
        return store
    
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF not found at {pdf_path}")
    
    logger.info("Extracting text from PDF...")
    text = extract_text_from_pdf(pdf_path)
    if not text:
        raise ValueError("No text extracted from the PDF.")
    
    logger.info("Chunking text...")
    chunks = chunk_text(text, chunk_size, overlap)
    logger.info(f"Created {len(chunks)} chunks.")

    # Batch embed chunks (embed_with_gemini accepts list[str] and returns list[vectors])
    logger.info("Requesting embeddings from Gemini (in batches)...")
    embeddings: List[List[float]] = embed_with_gemini(chunks)

    if not embeddings or len(embeddings) != len(chunks):
        raise RuntimeError("Embedding failed or returned mismatched count.")
    
    # Build FAISS store and add vectors
    store = FaissVectorStore(dim=EMBED_DIM)
    store.add(embeddings, chunks)
    logger.info("FAISS index built in-memory.")

    # Optionally save index
    if index_path:
        store.save(index_path)
        logger.info(f"Saved FAISS index to {index_path}")

    return store


def query_index(store: FaissVectorStore, query: str, top_k: int=5):
    """
    Embed the query and search the store for the top_k matching chunks.
    Prints the chunk text and L2 distance (lower = closer).
    """

    logger.info("\nEmbedding the query...")
    q_vecs = embed_with_gemini([query])
    q_vec = q_vecs[0]

    results = store.search(q_vec, k=top_k)
    if not results:
        logger.info("No results found.")
        return
    
    result_struct = []
    for rank, (chunk_text, dist) in enumerate(results, start=1):
        similarity = distance_to_similarity(dist)
        weighted = weighted_score(similarity=similarity, rank=rank)
        result_struct.append({
            "chunk": chunk_text,
            "distance": dist,
            "similarity": similarity,
            "rank": rank,
            "weighted_score": weighted_score
        })

    # Apply weighted scoring
    ranked_results = sort_by_weighted_score(result_struct)

    logger.info("\n=== Ranked Results (Weighted Score Prioritization) ===\n")
    for r in ranked_results:
        preview = r["chunk"].replace("\n", " ")
        if len(preview) > 400:
            preview = preview[:400] + "..."

        logger.info(
            f"Similarity: {r['similarity']:.4f} | "
            f"Distance: {r['distance']:.4f} | "
            f"Weighted Score: {r['weighted_score']:.4f}"
        )
        logger.info(f"  {preview}\n")


def interactive_loop(store: FaissVectorStore):
    """Simple CLI to enter queries repeatedly."""
    print("\nEnter a job description, skill phrase, or question to find matching resume sections.")
    print("Type 'exit' to quit.")

    while True:
        try:
            q = input("\nQuery> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("Exiting...")
            return
        if not q:
            continue
        if q.lower() in ("exit", "quit"):
            print("Exiting...")
            return
        query_index(store, q, top_k=5)


def main():
    # Build or load index
    try:
        store = build_index_from_pdf(PDF_PATH)
    except Exception as e:
        logger.info(f"Error building index: {e}")
        sys.exit(1)
    
    demo_query = (
        "Senior Data Scientist with experience in Python, pandas, scikit-learn, PyTorch, "
        "NLP, embeddings, and AWS/GCP deployment."
    )
    logger.info("\nRunning demo query to show top matches:")
    query_index(store, demo_query, top_k=5)

    # Enter interactive mode
    interactive_loop(store)


if __name__ == "__main__":
    main()