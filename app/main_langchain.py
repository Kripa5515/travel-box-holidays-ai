import sys
import os

# Project root ko path me add karein
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from module.sql_executor import sql_chain, execute_query, clean_sql_query, llm
from module.guardrails import is_query_relevant
from module.retrieval import generate_answer_from_database
from module.planner import get_famous_places
from module.weather import get_weather_forecast
from module.summarizer import generate_final_trip_summary
from module.token import count_tokens

def main():
    print("=" * 60)
    print("🤖 Welcome to LangChain Multi-Turn Travel Assistant")
    print("=" * 60)

    # Session State to track multi-turn dialogue
    session_state = {
        "expecting_date": False,
        "selected_package": None,
        "duration": "Standard",
        "price": "Standard Rate"
    }

    while True:
        question = input("\n📝 Enter your query (for exit press 'q'): ").strip()
        if question.lower() == 'q':
            print("Exiting... Alvida!")
            break

        if not question:
            print("Please type your query")
            continue

        try:
            # 🔄 Step B: Handle Travel Date Input (Turn 2)
            if session_state["expecting_date"]:
                travel_date = question
                package_title = session_state["selected_package"]
                duration = session_state["duration"]
                price = session_state["price"]

                print(f"\n⏳ Processing travel plan for '{package_title}' around date: '{travel_date}'...")
                
                print("📍 Step 1: Fetching famous places & itinerary recommendations...")
                places_info = get_famous_places(package_title, duration)

                print("🌤️ Step 2: Fetching seasonal weather forecast...")
                weather_info = get_weather_forecast(package_title, travel_date)

                print("📝 Step 3: Generating final combined trip summary...")
                final_summary = generate_final_trip_summary(
                    package_title=package_title,
                    duration=duration,
                    price=price,
                    places_info=places_info,
                    weather_info=weather_info,
                    travel_date=travel_date
                )

                tokens = count_tokens(final_summary)

                print("\n" + "=" * 50)
                print("🌟 YOUR CUSTOM TRAVEL PLAN & WEATHER SUMMARY:\n")
                print(final_summary)
                print(f"\n🔢 Tokens Used: {tokens}")
                print("=" * 50)

                # Reset state after multi-turn flow completes
                session_state["expecting_date"] = False
                session_state["selected_package"] = None
                continue

            # 🛡️ Step A: Guardrail Check
            print("\n⏳ Checking query relevance...") 
            if not is_query_relevant(question):
                print("\n" + "-" * 50)
                print("💡 Final Answer:\nI can only assist you with questions related to our services and travel packages. Please feel free to ask about our packages, pricing, or categories!")
                print("-" * 40)
                continue

            # 🔍 Step 1: SQL Generation & Execution
            print("\n⏳ Step 1: Generating SQL query...")
            raw_query = sql_chain.invoke({"question": question, "top_k": 5})
            sql_query = clean_sql_query(raw_query)
            print(f"🔍 Generated SQL Query: {sql_query}")

            print("\n⏳ Step 2: Executing database query...")
            db_result = execute_query.invoke(sql_query)
            print(f"📊 Raw DB Result: {db_result}")

            print("\n⏳ Step 3: Formatting initial response...")
            final_answer = generate_answer_from_database(question, sql_query, db_result, llm)

            is_empty_result = (db_result == "[]" or not db_result or db_result == "[(0,)]" or db_result == "")

            if not is_empty_result:
                # Set state for next turn (asking travel date)
                session_state["expecting_date"] = True
                
                # Simple parsing to catch package title from output/result if available
                session_state["selected_package"] = "Selected Travel Package from Query"
                
                final_answer += "\n\n💬 **Aap is trip ke liye kab travel plan kar rahe hain? **"

            tokens = count_tokens(final_answer)

            print("\n" + "-" * 50)
            print("💡 Answer:\n", final_answer)
            print(f"\n🔢 Tokens Used: {tokens}")
            print("-" * 40)

        except Exception as e:
            print(f"❌ Error occurred: {str(e)}")
            session_state["expecting_date"] = False

if __name__ == "__main__":
    main()