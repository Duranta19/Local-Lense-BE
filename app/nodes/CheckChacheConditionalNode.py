from app.states.AgentState import AgentState

def check_cache_conditional_node(state: AgentState):
    if state["cache_hit"]:
        return "END"
    return "continue"