
import os
import re
import sys
import logging

from collections import deque

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


# --------------------------------------------------
# Logging
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# --------------------------------------------------
# Project path
# --------------------------------------------------

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# --------------------------------------------------
# Project modules
# --------------------------------------------------

from module.sql_executor import (
    sql_chain,
    execute_query,
    clean_sql_query,
    llm
)

from module.weather import get_weather_forecast
from module.guardrails import classify_user_question
from module.retrieval import generate_answer_from_database
from module.token import count_tokens
from module.policy_retriever import retrieve_policy_context


# --------------------------------------------------
# FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="Travel Box AI Travel Assistant",
    description="AI-powered Travel Assistant API",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Local testing only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# Conversation history
# Local testing only: shared across all users.
# Stores last 50 conversation exchanges.
# --------------------------------------------------

conversation_history = deque(maxlen=50)


# --------------------------------------------------
# Request model
# --------------------------------------------------

class ChatRequest(BaseModel):

    question: str = Field(
        ...,
        min_length=1,
        description="User travel-related question"
    )


# --------------------------------------------------
# Extract destination from weather question
# --------------------------------------------------

def extract_weather_destination(question: str) -> str:

    patterns = [
        r"(?:weather|temperature|climate)\s+(?:in|at|for)\s+([A-Za-z][A-Za-z .'-]*)",
        r"([A-Za-z][A-Za-z .'-]*)\s+(?:ka|ki|ke)\s+weather"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            question,
            re.IGNORECASE
        )

        if match:
            return match.group(1).strip(" ?.,'")

    return "Goa"


# --------------------------------------------------
# Build conversation history
# --------------------------------------------------

def get_history_text():

    if not conversation_history:
        return ""

    history_text = []

    for index, item in enumerate(
        conversation_history,
        start=1
    ):

        history_text.append(
            f"Conversation {index}:\n"
            f"User: {item['question']}\n"
            f"Assistant: {item['answer']}"
        )

    return "\n\n".join(history_text)


# --------------------------------------------------
# Convert follow-up into standalone question
# --------------------------------------------------

def get_contextual_question(question: str) -> str:

    if not conversation_history:
        return question

    history_text = get_history_text()

    prompt = f"""
You are a conversation context resolver for a travel assistant.

Conversation History:
{history_text}

Current User Question:
{question}

Instructions:

1. Resolve references such as it, this, that, they and those.
2. Understand follow-up questions using previous conversation.
3. Resolve references to previously discussed packages,
   destinations, prices and services.
4. Preserve the user's original intent.
5. If unrelated to history, return the original question.
6. Do not answer the question.
7. Do not invent missing information.
8. Return only the standalone contextualized question.
"""

    try:

        response = llm.invoke(prompt)

        contextual_question = response.content

        if isinstance(contextual_question, str):

            contextual_question = contextual_question.strip()

            if contextual_question:
                return contextual_question

    except Exception:

        logging.exception(
            "Question context resolution failed"
        )

    return question


# --------------------------------------------------
# Identify relevant policy documents
# --------------------------------------------------

def detect_policy_types(
    question: str,
    category: str = ""
):

    text = f"{question} {category}".lower()

    package_keywords = [
        "package",
        "holiday",
        "tour",
        "honeymoon",
        "domestic",
        "international",
        "git",
        "itinerary",
        "trip"
    ]

    service_keywords = [
        "service",
        "flight",
        "air ticket",
        "train",
        "rail",
        "visa",
        "passport",
        "insurance",
        "forex",
        "cab",
        "car rental",
        "cruise",
        "helicopter",
        "corporate travel",
        "airport assistance",
        "travel assistance"
    ]

    policy_keywords = [
        "cancellation",
        "cancel",
        "refund",
        "refundable",
        "non-refundable",
        "terms",
        "conditions",
        "policy",
        "booking",
        "amendment",
        "modify",
        "modification",
        "reschedule",
        "payment",
        "charge",
        "penalty",
        "no-show",
        "no show",
        "reimbursement"
    ]

    is_policy_question = any(
        keyword in text
        for keyword in policy_keywords
    )

    if not is_policy_question:
        return []

    is_package = any(
        keyword in text
        for keyword in package_keywords
    )

    is_service = any(
        keyword in text
        for keyword in service_keywords
    )

    if is_package and not is_service:

        return [
            "holiday_package_terms"
        ]

    if is_service and not is_package:

        return [
            "general_services_terms"
        ]

    # Ambiguous question: retrieve both policies.

    return [
        "holiday_package_terms",
        "general_services_terms"
    ]


# --------------------------------------------------
# SQL safety validation
# --------------------------------------------------

def validate_generated_sql(sql_query: str):

    query = sql_query.strip()

    # Allow only SELECT statements

    if not re.match(
        r"^SELECT\b",
        query,
        re.IGNORECASE
    ):

        raise ValueError(
            "Only SELECT queries are allowed."
        )

    # Remove trailing semicolon

    query_without_trailing_semicolon = (
        query.rstrip(";").strip()
    )

    # Block multiple statements

    if ";" in query_without_trailing_semicolon:

        raise ValueError(
            "Multiple SQL statements are not allowed."
        )

    # Block potentially dangerous SQL keywords

    forbidden_keywords = [
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "TRUNCATE",
        "CREATE",
        "REPLACE",
        "GRANT",
        "REVOKE"
    ]

    for keyword in forbidden_keywords:

        if re.search(
            rf"\b{keyword}\b",
            query_without_trailing_semicolon,
            re.IGNORECASE
        ):

            raise ValueError(
                f"Forbidden SQL keyword detected: {keyword}"
            )

    # Restrict queries to approved views

    allowed_views = [
        "vw_travel_packages",
        "vw_services"
    ]

    found_allowed_view = any(
        re.search(
            rf"\b{view}\b",
            query_without_trailing_semicolon,
            re.IGNORECASE
        )
        for view in allowed_views
    )

    if not found_allowed_view:

        raise ValueError(
            "SQL query must use an approved database view."
        )

    return query_without_trailing_semicolon


# --------------------------------------------------
# Home endpoint
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "status": "success",
        "message": "Travel Box AI Travel Assistant API is running"
    }


# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


# --------------------------------------------------
# Conversation history endpoint
# --------------------------------------------------

@app.get("/api/v1/history")
def get_conversation_history():

    return {
        "status": "success",
        "total_exchanges": len(conversation_history),
        "history": list(conversation_history)
    }


# --------------------------------------------------
# Clear conversation history
# --------------------------------------------------

@app.delete("/api/v1/history")
def clear_conversation_history():

    conversation_history.clear()

    return {
        "status": "success",
        "message": "Conversation history cleared"
    }


# --------------------------------------------------
# Main chat endpoint
# --------------------------------------------------

@app.post("/api/v1/chat")
def chat(request: ChatRequest):

    question = request.question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:

        # ------------------------------------------
        # Step 1: Resolve question using history
        # ------------------------------------------

        contextual_question = get_contextual_question(
            question
        )

        logging.info(
            "User question: %s",
            contextual_question
        )

        # ------------------------------------------
        # Step 2: Classify question using guardrails
        # ------------------------------------------

        guardrail_result = classify_user_question(
            contextual_question
        )

        question_type = guardrail_result.question_type
        category = guardrail_result.category

        logging.info(
            "Question type: %s | Category: %s",
            question_type,
            category
        )

        db_result = ""

        # ------------------------------------------
        # Step 3: Handle irrelevant questions
        # ------------------------------------------

        if question_type == "irrelevant":

            final_answer = (
                "Sorry, I can only help with "
                "travel-related questions."
            )

            tokens = count_tokens(final_answer)

            conversation_history.append({
                "question": question,
                "answer": final_answer
            })

            return {
                "status": "success",
                "question": question,
                "contextual_question": contextual_question,
                "question_type": question_type,
                "category": category,
                "answer": final_answer,
                "tokens_used": tokens,
                "history_exchanges": len(conversation_history)
            }

        # ------------------------------------------
        # Step 4: Handle weather questions
        # ------------------------------------------

        elif question_type == "weather":

            destination = extract_weather_destination(
                contextual_question
            )

            db_result = get_weather_forecast(
                destination=destination,
                language="hinglish"
            )

        # ------------------------------------------
        # Step 5: Handle database questions
        # ------------------------------------------

        elif question_type == "database":

            logging.info("========== SQL DEBUG START ==========")
            logging.info("USER QUESTION: %s", contextual_question)

            # Step 1: Generate SQL
            raw_query = sql_chain.invoke({
                "question": contextual_question,
                "top_k": 6
            })

            logging.info("RAW SQL RESPONSE: %s", raw_query)

            # Step 2: Clean SQL
            sql_query = clean_sql_query(raw_query)

            logging.info("CLEANED SQL: %s", sql_query)

            # Step 3: Validate SQL
            safe_sql_query = validate_generated_sql(sql_query)

            logging.info("VALIDATED SQL: %s", safe_sql_query)

            # Step 4: Execute SQL
            db_result = execute_query.invoke(safe_sql_query)

            logging.info("DATABASE RESULT: %s", db_result)

            logging.info("========== SQL DEBUG END ==========")


        # ------------------------------------------
        # Step 6: Handle general travel questions
        # ------------------------------------------

        elif question_type == "general":
            db_result = ""
        else:
            raise ValueError(
                f"Unsupported question type: {question_type}"
            )

        # ------------------------------------------
        # Step 7: Detect relevant policy documents
        # ------------------------------------------

        policy_types = detect_policy_types(
            contextual_question,
            category
        )

        policy_context = ""

        # ------------------------------------------
        # Step 8: Retrieve policy from FAISS
        # ------------------------------------------

        if policy_types:

            try:

                policy_context = retrieve_policy_context(
                    question=contextual_question,
                    policy_types=policy_types,
                    k_per_policy=4
                )

                logging.info(
                    "Policy retrieval completed: %s",
                    policy_types
                )

            except Exception:

                logging.exception(
                    "FAISS policy retrieval failed"
                )

                policy_context = ""

        # ------------------------------------------
        # Step 9: Prepare conversation history
        # ------------------------------------------

        history_text = get_history_text()

        # ------------------------------------------
        # Step 10: Generate final AI response
        # ------------------------------------------

        final_answer = generate_answer_from_database(
            user_question=contextual_question,
            db_result=db_result,
            llm=llm,
            question_type=question_type,
            conversation_history=history_text,
            policy_context=policy_context
        )

        # ------------------------------------------
        # Step 11: Count tokens
        # ------------------------------------------

        tokens = count_tokens(final_answer)

        # ------------------------------------------
        # Step 12: Save conversation
        # ------------------------------------------

        conversation_history.append({
            "question": question,
            "answer": final_answer
        })

        # ------------------------------------------
        # Step 13: Return API response
        # ------------------------------------------

        return {
            "status": "success",
            "question": question,
            "contextual_question": contextual_question,
            "question_type": question_type,
            "category": category,
            "policy_types": policy_types,
            "policy_retrieved": bool(policy_context),
            "answer": final_answer,
            "tokens_used": tokens,
            "history_exchanges": len(conversation_history)
        }

    except HTTPException:
        raise

    except Exception as e:

        logging.exception(
            "Chat endpoint failed"
        )

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while processing your question."
        )
