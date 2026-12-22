
from module.graph.workflow import travel_graph


def test_travel_graph():

    initial_state = {
        "question": "What is the weather in Goa?",
        "question_type": "",
        "category": "",
        "destination": None,
        "db_result": None,
        "weather_result": None,
        "planner_result": None,
        "ticket_inquiry": None,
        "travel_mode": None,
        "source_city": None,
        "destination_city": None,
        "journey_date": None,
        "return_date": None,
        "passengers": None,
        "contact_number": None,
        "final_answer": None,
        "error": None,
    }

    result = travel_graph.invoke(initial_state)

    print("\n========== GRAPH RESULT ==========")
    print(result.get("final_answer"))

    print("\n========== COMPLETE STATE ==========")
    print(result)


if __name__ == "__main__":
    test_travel_graph()
