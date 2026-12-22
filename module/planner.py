
from module.sql_executor import llm


def get_famous_places(package_title: str, duration: str = "") -> str:
    """
    Package title aur duration ke basis par famous tourist places
    aur day-wise sightseeing itinerary suggest karta hai.
    """

    prompt = f"""
    You are an expert travel itinerary planner.

    Selected Travel Package: "{package_title}"
    Trip Duration: "{duration if duration else 'Not specified'}"

    Instructions:

    1. Identify the destination from the package title.
    2. Suggest famous tourist attractions, monuments, and sightseeing spots.
    3. If trip duration is available, create a day-wise itinerary.
    4. Distribute sightseeing places logically across the trip days.
    5. If duration is not available, suggest 4-5 famous attractions.
    6. Keep the response concise, engaging, and easy to understand.
    7. Do not invent package inclusions, hotel details, or transportation details.
    8. If the destination cannot be identified, ask the user to clarify it.

    Response Format:

    ## Recommended Places
    - Place name – Short description

    ## Suggested Day-wise Itinerary
    Day 1:
    - Sightseeing places

    Day 2:
    - Sightseeing places

    Note: This is a suggested itinerary, not a confirmed package schedule.
    """

    response = llm.invoke([
        {"role": "user", "content": prompt}
    ])

    return response.content.strip()
