from duckduckgo_search import DDGS
from typing import List

from app.states.AgentState import AgentState
from app.states.RawPlace import RawPlace


def ddg_search_node(state: AgentState) -> dict:
    """
    Search places/businesses using DuckDuckGo.
    """

    category = state.get("category", "")
    location = state.get("location_name", "")

    # Better natural search query
    query = f"best {category} in {location}"

    raw_places: List[RawPlace] = []

    try:

        with DDGS() as ddgs:

            results = ddgs.text(
                keywords=query,
                region="wt-wt",
                safesearch="moderate",
                max_results=10
            )

            for result in results:
                print("===Result==")
                print(result)
                raw_places.append(
                    RawPlace(
                        title=result.get("title", ""),
                        url=result.get("href", ""),
                        snippet=result.get("body", ""),
                    )
                )

    except Exception as e:

        print(f"DDG search error: {e}")

    return {
        **state,
        "search_query": query,
        "raw_places": raw_places,
    }