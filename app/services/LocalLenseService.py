from typing import TypedDict
from app.services.TextSanitizeService import TextSanitizeService
from app.utils.sementichash import SemanticHasher
from app.utils.hash import Hasher
from app.models.IntestPerser import IntentPerser

class SanitizedQueryResponse(TypedDict):
    original: str
    regex_cleaned: str
    semantic_cleaned: str
    embedding: list[float]

class LocalLenseService:
    def __init__(self):
        pass

    def orchestrator(self, query: str):
        try:
            textSanitize = TextSanitizeService()
            sanitized_query_response: SanitizedQueryResponse = textSanitize.query_clean(query)
            
            #semantic hash generation
            semantic_hasher = SemanticHasher()
            semantic_hash = semantic_hasher.semantic_hash(sanitized_query_response["embedding"])
            
            #exact hash generation
            hasher = Hasher()
            exact_hash = hasher.exact_hash(sanitized_query_response["semantic_cleaned"])
            

            print(f"Exact hash: {exact_hash}")
            print(f"Semantic hash: {semantic_hash}")
            # #redis cache check
            # redis_cache = RedisCache()
            # redis_cache_response = redis_cache.get(exact_hash)
            
            # #chroma db cache check
            # chroma_db_cache = ChromaSemanticCache()
            # chroma_db_cache_response = chroma_db_cache.search(semantic_hash)

            intent_parser = IntentPerser()
            intent_parser_response = intent_parser.parse(sanitized_query_response["semantic_cleaned"])
            return {
                "exact_hash": exact_hash,
                "semantic_hash": semantic_hash,
                "intent_parser_response": intent_parser_response,
            }
            
            
            
        except Exception as e:
            print(f"Local Lense Error: {str(e)}")
            raise Exception(f"Local Lense Error: {str(e)}")