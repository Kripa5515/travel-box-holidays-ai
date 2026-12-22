
import json
import os


# --------------------------------------------------
# Load configuration
# --------------------------------------------------

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

CONFIG_PATH = os.path.join(
    PROJECT_ROOT,
    "config",
    "config.json"
)


def load_config():
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


config = load_config()


# --------------------------------------------------
# Website information
# --------------------------------------------------

website_info = config.get("website_info", {})

PACKAGES_PAGE = website_info.get(
    "packages_page",
    "https://travelboxholidays.com/packages/"
)

SERVICES_PAGE = website_info.get(
    "services_page",
    "https://travelboxholidays.com/services/"
)

CONTACT_PAGE = website_info.get(
    "contact_page",
    "https://travelboxholidays.com/contact/"
)

SUPPORT_PHONE = website_info.get("support_phone", "")
SUPPORT_EMAIL = website_info.get("support_email", "")


def build_website_context():

    website_details = []

    if PACKAGES_PAGE:
        website_details.append(f"Packages Page: {PACKAGES_PAGE}")

    if SERVICES_PAGE:
        website_details.append(f"Services Page: {SERVICES_PAGE}")

    if CONTACT_PAGE:
        website_details.append(f"Contact Page: {CONTACT_PAGE}")

    if SUPPORT_PHONE:
        website_details.append(f"Verified Support Phone: {SUPPORT_PHONE}")

    if SUPPORT_EMAIL:
        website_details.append(f"Verified Support Email: {SUPPORT_EMAIL}")

    if not website_details:
        return "No verified website or contact information is configured."

    return "\n".join(website_details)


# --------------------------------------------------
# Check empty database result
# --------------------------------------------------

def is_empty_database_result(db_result):

    if db_result is None:
        return True

    if isinstance(db_result, str):

        normalized_result = db_result.strip().lower()

        empty_values = [
            "",
            "[]",
            "()",
            "none",
            "null",
            "no results",
            "no result",
            "no rows"
        ]

        return normalized_result in empty_values

    if isinstance(db_result, (list, tuple, dict)):
        return len(db_result) == 0

    return False


# --------------------------------------------------
# Policy context instructions
# --------------------------------------------------

def build_policy_instructions(policy_context):

    if policy_context and policy_context.strip():

        return f"""
Verified Travel Box Holidays Policy Context:

{policy_context}

Mandatory policy rules:

1. Use retrieved policy context for company-specific
   booking, cancellation, refund and amendment questions.

2. Do not invent cancellation percentages, refund
   timelines, fees, payment deadlines or exceptions.

3. If a requested condition is not mentioned in the
   retrieved policy, explicitly say that the exact
   condition is not specified in the available policy.

4. Do not interpret possible supplier charges as
   fixed Travel Box Holidays charges.

5. Distinguish confirmed policy statements from
   supplier-dependent conditions.

6. Use only the supplied policy excerpts.

7. Never contradict retrieved policy context.
"""

    return """
No relevant policy excerpts were retrieved.

If the user asks about Travel Box Holidays-specific
cancellation, refund, booking terms or other policies:

1. Do not invent or assume a policy.
2. Explain that the exact condition could not be verified.
3. Suggest checking the official contact page.
4. Only provide contact details explicitly configured
   as verified information.
"""


# --------------------------------------------------
# Main retrieval function
# --------------------------------------------------

def generate_answer_from_database(
    user_question: str,
    db_result,
    llm,
    question_type: str = "database",
    conversation_history: str = "",
    policy_context: str = ""
) -> str:

    # ----------------------------------------------
    # Conversation context
    # ----------------------------------------------

    if conversation_history and conversation_history.strip():

        conversation_context = f"""
Previous Conversation History:

{conversation_history}

Use previous conversation only when relevant.

Rules:
1. Understand follow-up questions.
2. Resolve references to packages, destinations,
   services and prices.
3. Do not treat previous answers as verified
   current database records.
4. Prioritize current database results.
"""

    else:

        conversation_context = """
There is no previous conversation history.
Answer the current question directly.
"""

    # ----------------------------------------------
    # Language instructions
    # ----------------------------------------------

    language_instructions = """
Language Instructions:

1. Identify the language used by the user.
2. Respond in the same language.
3. If the user writes Hinglish in Roman Hindi,
   respond naturally in Roman Hinglish.
4. If the user writes Hindi in Devanagari,
   respond in Devanagari Hindi.
5. If the user writes English,
   respond in simple professional English.
6. Do not unnecessarily switch languages.
"""

    # ----------------------------------------------
    # Verified website information
    # ----------------------------------------------

    website_context = f"""
Travel Box Holidays Verified Website Information:

{build_website_context()}

STRICT CONTACT INFORMATION RULES:

1. Only use contact details explicitly provided above.
2. Never generate, guess or assume a phone number.
3. Never generate, guess or assume an email address.
4. Never invent a WhatsApp number.
5. Never create an alternative website URL.
6. If a verified phone number is not available,
   do not provide any phone number.
7. If verified email is unavailable, do not provide
   any email address.
8. You may share the configured website page URLs.
9. Never use placeholder contact information.
"""

    # ----------------------------------------------
    # Policy instructions
    # ----------------------------------------------

    policy_instructions = build_policy_instructions(
        policy_context
    )

    # ----------------------------------------------
    # System prompt
    # ----------------------------------------------

    system_prompt = f"""
You are the AI Travel Assistant for Travel Box Holidays.

Your responsibilities include:

- Travel packages
- Domestic and international destinations
- Family and honeymoon packages
- Package prices and duration
- Travel services
- Weather-related travel questions
- General travel information
- Booking terms and conditions
- Cancellation and refund policies

{language_instructions}

{website_context}

{conversation_context}

{policy_instructions}

GENERAL BUSINESS ACCURACY RULES:

1. Do not invent Travel Box Holidays packages.
2. Do not invent prices or availability.
3. Use database results for Travel Box-specific
   package and service information.
4. If a database field is missing, say so.
5. Never expose SQL queries or internal implementation.
6. Never invent business contact information.
7. Never present assumptions as verified facts.
8. Do not use phone numbers or email addresses from
   general model knowledge or previous AI responses.
9. Previous AI-generated answers are not verified
   sources of business information.
10. Keep answers relevant and helpful.
11. Do not force promotional messages into every response.
12. Never claim that a package is unavailable unless
    the database result supports that conclusion.
13. Do not invent a package price to satisfy a budget.
"""

    # ----------------------------------------------
    # Question type: GENERAL
    # ----------------------------------------------

    if question_type == "general":

        prompt = f"""
User Question:
{user_question}

Policy Context:
{policy_context if policy_context else "No policy excerpts retrieved."}

Instructions:

1. Answer general travel questions using general knowledge.
2. For Travel Box Holidays-specific policy questions,
   use only retrieved policy context.
3. Do not invent company-specific cancellation,
   refund or booking conditions.
4. Do not claim a package is offered by Travel Box
   unless supported by database information.
5. If company-specific policy is unavailable,
   direct the user to the verified contact page.
6. Do not invent phone numbers, email addresses
   or contact information.

Generate the final response.
"""

    # ----------------------------------------------
    # Question type: WEATHER
    # ----------------------------------------------

    elif question_type == "weather":

        prompt = f"""
User Question:
{user_question}

Weather Information:
{db_result}

Instructions:

1. Answer using the weather information provided.
2. Do not invent temperatures, rainfall or forecasts.
3. Clearly mention if weather information is missing.
4. Do not present general climate information as
   a current forecast.
5. Do not invent business contact information.

Generate the final response.
"""

    # ----------------------------------------------
    # Question type: DATABASE
    # ----------------------------------------------

    elif question_type == "database":

        if is_empty_database_result(db_result):

            prompt = f"""
User Question:
{user_question}

Database Result:
No matching database records found.

Policy Context:
{policy_context if policy_context else "No policy excerpts retrieved."}

Instructions:

1. Clearly explain that no matching database records
   were found for the user's request.

2. If the user asked for packages under a specific
   budget, explain that no matching package was found
   within that budget based on the current database result.

3. Do not claim that no packages exist at all unless
   the database result establishes that fact.

4. Do not invent package names, prices, destinations,
   duration or availability.

5. If relevant policy context is available, use it
   only for policy-related questions.

6. Suggest the configured packages page when relevant.

7. Suggest the configured contact page when useful.

8. Never invent a phone number, email address,
   WhatsApp number or website URL.

9. If verified contact information is unavailable,
   do not provide any contact details.

Generate the final response.
"""

        else:

            prompt = f"""
User Question:
{user_question}

Database Result:
{db_result}

Retrieved Policy Context:
{policy_context if policy_context else "No policy excerpts retrieved."}

Instructions:

1. Use database results for package and service facts.
2. Use retrieved policy context for terms and conditions.
3. Combine both sources when the question requires them.
4. Include destination, duration and price when available.
5. Do not invent missing information.
6. If a requested policy condition is missing from
   retrieved excerpts, clearly say it is not specified.
7. Do not expose SQL queries or database implementation.
8. Keep the answer concise, structured and helpful.
9. If a package has no available price, do not
   estimate or assume its price.
10. If the database contains a budget-matching result,
    use the returned records to answer.
11. Never invent phone numbers, email addresses
    or other contact details.
12. Use only verified website links from the
    supplied website information.

Generate the final response.
"""

    else:

        raise ValueError(
            f"Unsupported question type: {question_type}"
        )

    # ----------------------------------------------
    # Invoke LLM
    # ----------------------------------------------

    response = llm.invoke([
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": prompt
        }
    ])

    answer = response.content

    if isinstance(answer, str):
        return answer.strip()

    return str(answer)
