from app.tools.ConfedenceScoring import calculate_confidence

from app.states.AgentState import AgentState

def scoring_node(state: AgentState):

    ranked = []

    for place in state["validated_places"]:

        result = calculate_confidence(
            place,
            place["search_evidence"],
            geo_score=0.7
        )

        ranked.append({
            **place,
            **result
        })

    ranked.sort(
        key=lambda x: x["confidence_score"],
        reverse=True
    )
    state["ranked_places"] = ranked
    return state