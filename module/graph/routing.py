from typing import Literal
from module.graph.state import TravelState

def route_after_guardrail(
    state: TravelState
) -> Literal["weather", "database", "planner", "ticket_inquiry", "response"]:
    """
    Guardrail node ke result ke basis par next node decide karta hai.
    """

    question_type = state.get("question_type", "").lower()
    category = state.get("category", "").lower()

    # Agar guardrail mein error hai
    if state.get("error"):
        return "response"

    # Irrelevant question
    if question_type in ["irrelevant", "out_of_scope"]:
        return "response"

    # Weather related query
    if question_type == "weather" or category == "weather":
        return "weather"

    # Travel itinerary / famous places
    if question_type in ["planner", "itinerary"] or category in [
        "planner",
        "itinerary"
    ]:
        return "planner"

    # Ticket inquiry
    if question_type in ["ticket_inquiry", "ticket"] or category in [
        "ticket_inquiry",
        "ticket"
    ]:
        return "ticket_inquiry"

    # Default: Database query
    return "database"


def route_after_processing(
    state: TravelState
) -> Literal["response"]:
    """
    Processing node ke baad final response node execute karega.
    """

    return "response"