from typing import Any, TypedDict, Optional

class TravelState(TypedDict, total=False):

    # User Input
    question: str

    # Guardrail Classification
    question_type: str
    category: str

    # Destination Extraction
    destination: Optional[str]

    # Database Result
    db_result: Optional[Any]

    # Weather Result
    weather_result: Optional[str]

    # Planner Result
    planner_result: Optional[str]

    # Ticket Inquiry
    ticket_inquiry: Optional[dict]
    travel_mode: Optional[str]
    source_city: Optional[str]
    destination_city: Optional[str]
    journey_date: Optional[str]
    return_date: Optional[str]
    passengers: Optional[int]
    contact_number: Optional[str]
    fare_options: Optional[list]

    # Final Response
    final_answer: Optional[str]

    # Error Handling
    error: Optional[str]