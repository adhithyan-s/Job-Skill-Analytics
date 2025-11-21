import google.generativeai as genai
import os
from src.config.load_env import load_dotenv

load_dotenv()

def embed_with_gemini(texts):
    """
    Generate embeddings using Google's Gemini model (text-embedding-004).
    Accepts a single string or a list of strings.
    Returns a list of embedding vectors.
    """

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in the environment.")
    
    genai.configure(api_key=api_key)

    # Ensure input is a list
    if isinstance(texts, str):
        texts = [texts]

    embeddings = []
    for t in texts:
        response = genai.embed_content(
            model="models/text-embedding-004",
            content=t
        )
        embeddings.append(response["embedding"])

    return embeddings