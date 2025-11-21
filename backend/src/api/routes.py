import os
from fastapi import APIRouter, UploadFile, File, Form
from src.utils.pdf_reader import extract_text_from_pdf
from src.utils.chunking import chunk_text
from src.llm.embedding import embed_with_gemini
from src.vector_store.faiss_store import FaissVectorStore
from src.utils.similarity_utils import distance_to_similarity, weighted_score

router = APIRouter()

EMBED_DIM = 768
CHUNK_SIZE = 500
OVERLAP = 100
RESOURCES_DIR = "src/resources"
RESUME_DIR = os.path.join(RESOURCES_DIR, "resumes")
INDEX_DIR = os.path.join(RESOURCES_DIR, "indexes")

def get_index_path(filename: str):
    name = os.path.splitext(filename)[0]
    return os.path.join(INDEX_DIR, f"{name}.index")


@router.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):
    os.makedirs(RESUME_DIR, exist_ok=True)

    pdf_path = os.path.join(RESUME_DIR, file.filename)

    with open(pdf_path, "wb") as f:
        f.write(await file.read())

    return {
        "message": "Resume uploaded",
        "pdf_path": pdf_path
    }


@router.post("/match-post")
async def match_job(
    job_description: str = Form(...),
    resume_name: str = Form(...)
):
    pdf_path = os.path.join(RESUME_DIR, resume_name)
    index_path = get_index_path(resume_name)

    # --- Load / Build FAISS ---
    store = FaissVectorStore(EMBED_DIM)
    
    if os.path.exists(index_path):
        store.load(index_path)
    else:
        # Build index
        text = extract_text_from_pdf(pdf_path)
        chunks = chunk_text(text, CHUNK_SIZE, OVERLAP)
        embeddings = embed_with_gemini(chunks)

        store.add(embeddings, chunks)
        store.save(index_path)

    # --- Search query ---
    query_vec = embed_with_gemini([job_description])[0]
    results = store.search(query_vec, k=5)

    final = []
    for rank, (chunk, dist) in enumerate(results, start=1):
        sim = distance_to_similarity(dist)
        score = weighted_score(sim, rank)
        final.append({
            "chunk": chunk,
            "distance": dist,
            "similarity": sim,
            "score": score
        })

    return {
        "match_score": max([x["score"] for x in final]),
        "results": final
    }