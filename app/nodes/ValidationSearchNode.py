from app.tools.SearchValidation import search_place_evidence
from app.states.AgentState import AgentState

def validation_search_node(state: AgentState):

    validated = []

    city = state["location_name"]

    for place in state["raw_places"]:
        evidence = search_place_evidence(
            place,
            city
        )

        validated.append({
            **place,
            **evidence
        })

    state["validated_places"] = validated
    return state