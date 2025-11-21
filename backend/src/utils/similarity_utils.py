def distance_to_similarity(distance: float) -> float:
    """
    Convert FAISS L2 distance to a human-readable similarity score (0–100).
    Assumes embeddings are L2-normalized.
    """

    cosine = 1 - (distance ** 2) / 2
    similarity = ((cosine + 1) / 2) * 100

    # Clamp values to [0, 100]
    return max(0, min(100, similarity))

def weighted_score(similarity: float, rank: int, weight_decay: float = 0.85) -> float:
    """
    Convert similarity + rank into a weighted score.
    Higher similarity = better.
    Higher rank (lower numerical position) = better.
    weight_decay controls how fast weight reduces.
    """
    weight = weight_decay ** (rank - 1) # rank1=1.0, rank2=0.85, rank3=0.7225...
    return similarity * weight

def sort_by_weighted_score(results_with_sim):
    """
    Input: list of dicts = 
        { "chunk": str, "distance": float, "similarity": float }
    
    Output: same list sorted by weighted score
    """
    scored = []
    for rank, item in enumerate(results_with_sim, start=1):
        w_score = weighted_score(item["similarity"], rank)
        item["weighted_score"] = w_score
        scored.append(item)

    return sorted(scored, key=lambda x: x["weighted_score"], reverse=True)