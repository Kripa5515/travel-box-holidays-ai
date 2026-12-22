import os
from dotenv import load_dotenv
from langchain_community.utilities import SQLDatabase

# Load env file
env_path = os.path.join(os.path.dirname(__file__), "..", "config", ".env")
load_dotenv(os.path.abspath(env_path))

# Load database attributs from .env file
db_host = os.getenv("LOCAL_DB_HOST")
db_name = os.getenv("LOCAL_DB_NAME")
db_user = os.getenv("LOCAL_DB_USER")
db_password = os.getenv("LOCAL_DB_PASSWORD")

# Craete database uri
db_uri = f"mysql+mysqlconnector://{db_user}:{db_password}@{db_host}/{db_name}"

# # Allow table name to LLM get the Schema
# ALLOWED_TABLES = ["wp_posts", "wp_postmeta", "wp_terms", "wp_term_taxonomy", "wp_term_relationships"]

# # Langchain Database Instance
# db = SQLDatabase.from_uri(db_uri, include_tables=ALLOWED_TABLES)

ALLOWED_TABLES = ["vw_services", "vw_travel_packages"]
db = SQLDatabase.from_uri(db_uri, include_tables=ALLOWED_TABLES, view_support=True)

# print("Available tables/views:", db.get_usable_table_names())
# print(db.get_table_info())