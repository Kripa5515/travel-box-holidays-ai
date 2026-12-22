
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / "config" / ".env")

INDEX_DIR = BASE_DIR / "data" / "faiss" / "policy_index"

POLICY_TYPES = {
    "package": "holiday_package_terms",
    "service": "general_services_terms"
}


def load_policy_vector_store():
    """Load the existing FAISS policy index."""

    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY missing in config/.env")

    if not INDEX_DIR.exists():
        raise FileNotFoundError(
            f"FAISS index not found: {INDEX_DIR}"
        )

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    vector_store = FAISS.load_local(
        str(INDEX_DIR),
        embeddings,
        allow_dangerous_deserialization=True
    )

    return vector_store


def retrieve_policy_context(
    question: str,
    policy_types: list,
    k_per_policy: int = 3
) -> str:
    """
    Retrieve relevant policy chunks from FAISS.

    policy_types:
        ["holiday_package_terms"]
        ["general_services_terms"]
        Both, when required.
    """

    if not question or not question.strip():
        return ""

    vector_store = load_policy_vector_store()

    retrieved_sections = []

    for policy_type in policy_types:

        documents = vector_store.similarity_search(
            query=question,
            k=k_per_policy,
            filter={
                "policy_type": policy_type
            }
        )

        for doc in documents:

            source = doc.metadata.get(
                "source", "Unknown"
            )

            page = doc.metadata.get(
                "page", "Unknown"
            )

            retrieved_sections.append(
                f"""
Source: {source}
Page: {page}
Policy Type: {policy_type}

Content:
{doc.page_content}
"""
            )

    if not retrieved_sections:
        return "No relevant policy information found."

    return "\n\n--- POLICY SECTION ---\n\n".join(
        retrieved_sections
    )


if __name__ == "__main__":

    question = (
        "What are the cancellation and refund "
        "conditions for a holiday package?"
    )

    context = retrieve_policy_context(
        question=question,
        policy_types=[
            POLICY_TYPES["package"]
        ],
        k_per_policy=3
    )

    print("\n========== RETRIEVED POLICY ==========\n")
    print(context)
