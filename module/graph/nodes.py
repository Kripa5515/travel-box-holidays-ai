
from typing import Any

from module.guardrails import classify_user_question
from module.sql_executor import sql_chain, execute_query, clean_sql_query, llm
from module.weather import get_weather_forecast
from module.retrieval import generate_answer_from_database
from module.planner import get_famous_places

from module.graph.state import TravelState


# --------------------------------------------------
# 1. GUARDRAIL NODE
# --------------------------------------------------

def guardrail_node(state: TravelState) -> dict:
    """
    Classifies the user's question into:
    weather, database, general, or irrelevant.
    """

    question = state.get("question", "").strip()

    try:
        result = classify_user_question(question)

        # Supports both Pydantic object and dictionary results
        if isinstance(result, dict):
            question_type = result.get("question_type", "general")
            category = result.get("category", "")
            destination = result.get("destination")
            is_relevant = result.get("is_relevant", True)
        else:
            question_type = result.question_type
            category = getattr(result, "category", "")
            destination = getattr(result, "destination", None)
            is_relevant = getattr(result, "is_relevant", True)

        if not is_relevant:
            question_type = "irrelevant"

        return {
            "question_type": question_type,
            "category": category,
            "destination": destination,
            "error": None
        }

    except Exception as e:
        return {
            "error": f"Guardrail classification failed: {str(e)}"
        }


# --------------------------------------------------
# 2. WEATHER NODE
# --------------------------------------------------

def weather_node(state: TravelState) -> dict:
    """
    Fetches weather forecast for the extracted destination.
    """

    destination = state.get("destination")

    if not destination:
        return {
            "weather_result": None,
            "final_answer": "Please tell me the destination for which you want the weather forecast."
        }

    try:
        weather_result = get_weather_forecast(
            destination=destination,
            language="hinglish"
        )

        return {
            "weather_result": weather_result,
            "error": None
        }

    except Exception as e:
        return {
            "error": f"Weather service failed: {str(e)}"
        }


# --------------------------------------------------
# 3. DATABASE NODE
# --------------------------------------------------

def database_node(state: TravelState) -> dict:
    """
    Generates SQL using LangChain and executes the query.
    """

    question = state.get("question", "")

    try:
        raw_query = sql_chain.invoke({
            "question": question,
            "top_k": 6
        })

        sql_query = clean_sql_query(raw_query)

        db_result = execute_query.invoke(sql_query)

        return {
            "db_result": db_result,
            "error": None
        }

    except Exception as e:
        return {
            "db_result": None,
            "error": f"Database operation failed: {str(e)}"
        }


# --------------------------------------------------
# 4. PLANNER NODE
# --------------------------------------------------

def planner_node(state: TravelState) -> dict:
    """
    Suggests famous places and sightseeing itinerary.
    """

    package_title = state.get("package_title") or state.get("question", "")
    duration = state.get("duration", "")

    try:
        planner_result = get_famous_places(
            package_title=package_title,
            duration=duration
        )

        return {
            "planner_result": planner_result,
            "error": None
        }

    except Exception as e:
        return {
            "error": f"Planner operation failed: {str(e)}"
        }


# --------------------------------------------------
# 5. TICKET INQUIRY NODE
# --------------------------------------------------

def ticket_inquiry_node(state: TravelState) -> dict:
    """
    Processes basic flight, train, or bus ticket inquiries.
    This node does not perform actual ticket booking.
    """

    try:
        from module.ticket_inquiry import create_ticket_inquiry

        ticket_result = create_ticket_inquiry(
            travel_mode=state.get("travel_mode", ""),
            source_city=state.get("source_city", ""),
            destination_city=state.get("destination_city", ""),
            journey_date=state.get("journey_date", ""),
            passengers=state.get("passengers") or 1,
            return_date=state.get("return_date"),
            contact_number=state.get("contact_number")
        )

        return {
            "ticket_inquiry": ticket_result,
            "fare_options": ticket_result.get("options", []),
            "error": None
        }

    except Exception as e:
        return {
            "error": f"Ticket inquiry failed: {str(e)}"
        }


# --------------------------------------------------
# 6. RESPONSE NODE
# --------------------------------------------------

def response_node(state: TravelState) -> dict:
    """
    Prepares the final response based on the node results.
    """

    # Handle errors
    if state.get("error"):
        return {
            "final_answer": (
                "Sorry, I could not process your request. "
                f"Reason: {state['error']}"
            )
        }

    question_type = state.get("question_type")

    # Irrelevant question
    if question_type == "irrelevant":
        return {
            "final_answer": (
                "I can help you with travel packages, destinations, "
                "weather, itineraries, and ticket inquiries. "
                "Please ask a travel-related question."
            )
        }

    # Weather response
    if state.get("weather_result"):
        return {
            "final_answer": state["weather_result"]
        }

    # Planner response
    if state.get("planner_result"):
        return {
            "final_answer": state["planner_result"]
        }

    # Ticket inquiry response
    if state.get("ticket_inquiry"):
        return {
            "final_answer": str(state["ticket_inquiry"])
        }

    # Database / General response
    try:
        answer = generate_answer_from_database(
            user_question=state.get("question", ""),
            db_result=state.get("db_result", ""),
            llm=llm,
            question_type=question_type
        )

        return {
            "final_answer": answer
        }

    except Exception as e:
        return {
            "error": f"Response generation failed: {str(e)}",
            "final_answer": "Sorry, I could not generate a response."
        }
