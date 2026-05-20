from typing import TypedDict
from app.services.TextSanitizeService import TextSanitizeService
from app.utils.sementichash import SemanticHasher
from app.utils.hash import Hasher
from app.models.IntestPerser import IntentPerser
from app.tools.LocationResolver import LocationResolver
from app.states.AgentState import AgentState
from app.states.RawPlace import RawPlace
from app.states.ScoredPlace import ScoredPlace
from typing import TypedDict, List
from app.nodes.DdgSearchNodeode import ddg_search_node
from app.nodes.OverpassSearchNode import overpass_search_node
from app.nodes.FourSqureSearchNode import FoursquareSearchService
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
            # intent_parser_response =  {"intent": {'category': 'restaurant', 'subcategory': None, 'location_raw': 'dhaka', 'max_results': 5, 'filters': {'open_now': None, 'min_rating': None, 'max_price': None}, 'search_query': 'restaurant dhaka', 'overpass_query': '[out:json][timeout:25];\n(\n  node["amenity"="restaurant"](around:7000,{lat},{lng});\n  way["amenity"="restaurant"](around:7000,{lat},{lng});\n  relation["amenity"="restaurant"](around:7000,{lat},{lng});\n);\nout center 5;'}}

            locationResolver = LocationResolver()
            resolved_location = locationResolver.resolve(intent_parser_response["intent"]["location_raw"])
            
            agentState: AgentState = {
                "lat": resolved_location["lat"],
                "lng": resolved_location["lng"],
                "location_name": resolved_location["display_name"],
                "category": intent_parser_response["intent"]["category"],
                "max_results": intent_parser_response["intent"]["max_results"],
                "filters": intent_parser_response["intent"]["filters"],
                "search_query": intent_parser_response["intent"]["search_query"],
                # "overpass_query": intent_parser_response["intent"]["overpass_query"],
            }

            #ddg node
            # ddgSearchResponse = ddg_search_node(agentState)
            # print("========DDG Search Response========")
            # print(ddgSearchResponse)
            # print("================================")

            fsqSearch = FoursquareSearchService().search_places_fsq(agentState)
            print("========FSQ Search Response========")
            print(fsqSearch)
            print("================================")
            # ops = overpass_search_node(agentState)
            # print("========Overpass Search Response========")
            # print(ops)
            # print("================================")
            
            # if not ops["raw_places"]:
            #     ddgs = ddg_search_node(agentState)
            #     print("========DDG Search Response========")
            #     print(ddgs)
            #     print("================================")
            #     ops = ddgs
            
            return {
                # "exact_hash": exact_hash,
                # "semantic_hash": semantic_hash,
                "intent_parser_response": intent_parser_response,
                "resolved_location": resolved_location,
                "search_result": fsqSearch
            }
            
            
            
        except Exception as e:
            print(f"Local Lense Error: {str(e)}")
            raise Exception(f"Local Lense Error: {str(e)}")