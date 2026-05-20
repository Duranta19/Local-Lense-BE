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
from app.nodes.FourSqureSearchNode import FoursquareSearchService
from app.nodes.ValidationSearchNode import validation_search_node
from app.nodes.ScoringNode import scoring_node

from langgraph.graph import StateGraph, END
class SanitizedQueryResponse(TypedDict):
    original: str
    regex_cleaned: str
    semantic_cleaned: str
    embedding: list[float]

class LocalLenseService:
    def __init__(self):
        pass
        
    async def stream_orchestrator(self, query: str):
        import json
        import asyncio
        try:
            textSanitize = TextSanitizeService()
            sanitized_query_response: SanitizedQueryResponse = textSanitize.query_clean(query)
            
            #semantic hash generation
            semantic_hasher = SemanticHasher()
            semantic_hash = semantic_hasher.semantic_hash(sanitized_query_response["embedding"])
            
            #exact hash generation
            hasher = Hasher()
            exact_hash = hasher.exact_hash(sanitized_query_response["semantic_cleaned"])

            # Prepare initial agent state
            agent_state: AgentState = {
                "query": sanitized_query_response["semantic_cleaned"]
            }

            # Build the state graph
            builder = StateGraph(AgentState)

            builder.add_node("intent_parser_node", IntentPerser().parse)
            builder.add_node("location_resolver_node", LocationResolver().resolve)
            builder.add_node("search_node", FoursquareSearchService().search_places_fsq)
            builder.add_node("validation_search_node", validation_search_node)
            builder.add_node("scoring_node", scoring_node)

            builder.set_entry_point("intent_parser_node")
            builder.add_edge("intent_parser_node", "location_resolver_node")
            builder.add_edge("location_resolver_node", "search_node")
            builder.add_edge("search_node", "validation_search_node")
            builder.add_edge("validation_search_node", "scoring_node")
            builder.add_edge("scoring_node", END)

            local_lense_graph = builder.compile()

            async for event in local_lense_graph.astream(agent_state):
                for node_name, state_update in event.items():
                    yield f"data: {json.dumps({'node': node_name, 'status': 'completed'})}\n\n"
                    await asyncio.sleep(0) # Yield control back to event loop
                    
                if "scoring_node" in event:
                    final_result = event["scoring_node"].get("ranked_places", [])
                    yield f"data: {json.dumps({'node': 'final_result', 'data': final_result})}\n\n"

        except Exception as e:
            print(f"Local Lense Error: {str(e)}")
            yield f"data: {json.dumps({'error': str(e)})}\n\n"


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
            

            # print(f"Exact hash: {exact_hash}")
            # print(f"Semantic hash: {semantic_hash}")
            # #redis cache check
            # redis_cache = RedisCache()
            # redis_cache_response = redis_cache.get(exact_hash)
            
            # #chroma db cache check
            # chroma_db_cache = ChromaSemanticCache()
            # chroma_db_cache_response = chroma_db_cache.search(semantic_hash)

            # Prepare initial agent state
            agent_state: AgentState = {
                "query": sanitized_query_response["semantic_cleaned"]
            }

            # Build the state graph
            builder = StateGraph(AgentState)

            builder.add_node("intent_parser_node", IntentPerser().parse)
            builder.add_node("location_resolver_node", LocationResolver().resolve)
            builder.add_node("search_node", FoursquareSearchService().search_places_fsq)
            builder.add_node("validation_search_node", validation_search_node)
            builder.add_node("scoring_node", scoring_node)

            builder.set_entry_point("intent_parser_node")
            builder.add_edge("intent_parser_node", "location_resolver_node")
            builder.add_edge("location_resolver_node", "search_node")
            builder.add_edge("search_node", "validation_search_node")
            builder.add_edge("validation_search_node", "scoring_node")
            builder.add_edge("scoring_node", END)

            local_lense_graph = builder.compile()

            final_state = local_lense_graph.invoke(agent_state)

            return final_state["ranked_places"]
            
        except Exception as e:
            print(f"Local Lense Error: {str(e)}")
            raise Exception(f"Local Lense Error: {str(e)}")