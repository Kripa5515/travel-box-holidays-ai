
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Project root
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / "config" / ".env")

PDF_DIR = BASE_DIR / "data" / "terms_conditions" / "general"
INDEX_DIR = BASE_DIR / "data" / "faiss" / "policy_index"

POLICY_FILES = {
    "general_package_terms.pdf": "holiday_package_terms",
    "general_services_terms.pdf": "general_services_terms",
}


def create_policy_index():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY missing in config/.env")

    all_chunks = []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=120
    )

    for filename, policy_type in POLICY_FILES.items():
        pdf_path = PDF_DIR / filename

        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        print(f"\nLoading: {filename}")

        loader = PyPDFLoader(str(pdf_path))
        documents = loader.load()

        if not documents:
            raise ValueError(f"No text extracted from {filename}")

        chunks = splitter.split_documents(documents)

        for chunk in chunks:
            chunk.metadata.update({
                "policy_scope": "global",
                "policy_type": policy_type,
                "source": filename,
                "version": "1.0"
            })

        all_chunks.extend(chunks)

        print(f"Pages loaded: {len(documents)}")
        print(f"Chunks created: {len(chunks)}")

    if not all_chunks:
        raise ValueError("No policy chunks available for indexing")

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    vector_store = FAISS.from_documents(
        documents=all_chunks,
        embedding=embeddings
    )

    INDEX_DIR.mkdir(parents=True, exist_ok=True)

    vector_store.save_local(str(INDEX_DIR))

    print("\n================================")
    print("Policy FAISS index created!")
    print(f"Total chunks: {len(all_chunks)}")
    print(f"Index location: {INDEX_DIR}")
    print("================================")


if __name__ == "__main__":
    create_policy_index()
