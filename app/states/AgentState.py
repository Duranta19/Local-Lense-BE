from typing import TypedDict, List, Annotated
from app.states.RawPlace import RawPlace
from app.states.ScoredPlace import ScoredPlace
from langchain_core.messages import BaseMessage
import operator
class AgentState(TypedDict):
    # ── inputs ────────────────────────────────────────────────
    embedding: list[float]
    semantic_hash: str
    exact_hash: str
    cache_hit: bool

    query:         str
    category:      str          # e.g. "coffee shops", "rooftop restaurants"
    sub_category: str
    filters:       dict         # filters for Foursquare search
    max_results:   int          # maximum number of results for Foursquare search
    location_raw:  str

    lat:           float
    lng:           float
    location_name: str          # human-readable, e.g. "Gulshan, Dhaka"

    # ── pipeline state ────────────────────────────────────────
    messages:      Annotated[List[BaseMessage], operator.add]
    raw_places: list[dict]
    validated_places: list[dict]
    ranked_places: list[dict]