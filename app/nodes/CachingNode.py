import json
from app.states.AgentState import AgentState
from app.caches.RedisCache import RedisCache
from app.caches.ChromaDbCache import ChromaSemanticCache
from app.utils.hash import Hasher

def caching_node(state: AgentState):

    hasher = Hasher()
    redis_cache = RedisCache()
    chroma_db_cache = ChromaSemanticCache()
    
    redis_cache.set(state["exact_hash"], state, ttl=3600)
    chroma_db_cache.add(
        state["semantic_hash"],
        state["embedding"],
        json.dumps(state.get("ranked_places", [])),
        {"query": state.get("query", ""), "exact_hash": state.get("exact_hash", "")}
    )
    
    return state