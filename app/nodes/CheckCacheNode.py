import json
from app.states.AgentState import AgentState
from app.caches.RedisCache import RedisCache
from app.caches.ChromaDbCache import ChromaSemanticCache
from app.utils.hash import Hasher

def check_cache_node(state: AgentState):
    print(f"Cheking cache...", state["query"])
    hasher = Hasher()
    redis_cache = RedisCache()
    chroma_db_cache = ChromaSemanticCache()
    
    cached_state = redis_cache.get(state["exact_hash"])
    
    if cached_state:
        return {**cached_state, "cache_hit": True}

    chroma_results = chroma_db_cache.search(
        state["embedding"],
        top_k=1
    )

    SIMILARITY_THRESHOLD = 0.3

    if chroma_results and chroma_results.get("ids") and chroma_results["ids"][0]:
        distance = chroma_results["distances"][0][0]
        if distance < SIMILARITY_THRESHOLD:
            cached_documents = chroma_results["documents"][0][0]
            cached_ranked_places = json.loads(cached_documents) if cached_documents else []
            return {**state, "cache_hit": True, "ranked_places": cached_ranked_places}
    
    return {
        **state,
        "cache_hit": False
    }