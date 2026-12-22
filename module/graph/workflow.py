from langgraph.graph import StateGraph, END
from module.graph.state import TravelState
from module.graph.nodes import (
    guardrail_node,
    weather_node,
    database_node,
    planner_node,
    ticket_inquiry_node,
    response_node
)

from module.graph.routing import (
    route_after_guardrail,
    route_after_processing
)


def build_travel_graph():
    """
    Complete Travel Assistant LangGraph workflow create karta hai.
    """

    # Step 1: StateGraph initialize
    workflow = StateGraph(TravelState)

    # Step 2: Nodes register
    workflow.add_node("guardrail", guardrail_node)
    workflow.add_node("weather", weather_node)
    workflow.add_node("database", database_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("ticket_inquiry_node", ticket_inquiry_node)
    workflow.add_node("response", response_node)

    # Step 3: Entry point
    workflow.set_entry_point("guardrail")

    # Step 4: Conditional routing after guardrail
    workflow.add_conditional_edges(
        "guardrail",
        route_after_guardrail,
        {
            "weather": "weather",
            "database": "database",
            "planner": "planner",
            "ticket_inquiry": "ticket_inquiry_node",
            "response": "response"
        }
    )

    # Step 5: Processing nodes connect to response
    workflow.add_conditional_edges(
        "weather",
        route_after_processing,
        {
            "response": "response"
        }
    )

    workflow.add_conditional_edges(
        "database",
        route_after_processing,
        {
            "response": "response"
        }
    )

    workflow.add_conditional_edges(
        "planner",
        route_after_processing,
        {
            "response": "response"
        }
    )

    workflow.add_conditional_edges(
        "ticket_inquiry_node",
        route_after_processing,
        {
            "response": "response"
        }
    )

    # Step 6: Response ke baad workflow end
    workflow.add_edge("response", END)

    # Step 7: Compile graph
    app = workflow.compile()

    return app


# Compiled graph instance
travel_graph = build_travel_graph()
