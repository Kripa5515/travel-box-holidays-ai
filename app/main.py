import sys
import os

# Project root ko path me add karein
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from module.retrieval import fetch_data_from_mysql
from module.llm import generate_llm_response, generate_sql_query
from module.token import count_tokens

# Aapke database ka schema (LLM ko batane ke liye ki kaunsi table hai)
DATABASE_SCHEMA = """

Table: wp_posts
Columns:
- ID bigint(20) unsigned NOT NULL AUTO_INCREMENT,
- post_author bigint(20) unsigned NOT NULL DEFAULT 0,
- post_date datetime NOT NULL DEFAULT '0000-00-00 00:00:00',
- post_date_gmt datetime NOT NULL DEFAULT '0000-00-00 00:00:00',
- post_content longtext COLLATE utf8mb4_unicode_520_ci NOT NULL,
- post_title text COLLATE utf8mb4_unicode_520_ci NOT NULL,
- post_excerpt text COLLATE utf8mb4_unicode_520_ci NOT NULL,
- post_status varchar(20) COLLATE utf8mb4_unicode_520_ci NOT NULL DEFAULT 'publish',
- comment_status varchar(20) COLLATE utf8mb4_unicode_520_ci NOT NULL DEFAULT 'open',
- ping_status varchar(20) COLLATE utf8mb4_unicode_520_ci NOT NULL DEFAULT 'open',
- post_password varchar(255) COLLATE utf8mb4_unicode_520_ci NOT NULL DEFAULT '',
- post_name varchar(200) COLLATE utf8mb4_unicode_520_ci NOT NULL DEFAULT '',
- to_ping text COLLATE utf8mb4_unicode_520_ci NOT NULL,
- pinged text COLLATE utf8mb4_unicode_520_ci NOT NULL,
- post_modified datetime NOT NULL DEFAULT '0000-00-00 00:00:00',
- post_modified_gmt datetime NOT NULL DEFAULT '0000-00-00 00:00:00',
- post_content_filtered longtext COLLATE utf8mb4_unicode_520_ci NOT NULL,
- post_parent bigint(20) unsigned NOT NULL DEFAULT 0,
- guid varchar(255) COLLATE utf8mb4_unicode_520_ci NOT NULL DEFAULT '',
- menu_order int(11) NOT NULL DEFAULT 0,
- post_type varchar(20) COLLATE utf8mb4_unicode_520_ci NOT NULL DEFAULT 'post',
- post_mime_type varchar(100) COLLATE utf8mb4_unicode_520_ci NOT NULL DEFAULT '',
- comment_count bigint(20) NOT NULL DEFAULT 0,
- PRIMARY KEY (ID),
- KEY post_name (post_name(191)),
- KEY type_status_date (post_type,post_status,post_date,ID),
- KEY post_parent (post_parent),
- KEY post_author (post_author),
- KEY type_status_author (post_type,post_status,post_author)

Table : wp_postmeta
- Columns:
- meta_id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
- post_id bigint(20) unsigned NOT NULL DEFAULT 0,
- meta_key varchar(255) COLLATE utf8mb4_unicode_520_ci DEFAULT NULL,
- meta_value longtext COLLATE utf8mb4_unicode_520_ci DEFAULT NULL,
- PRIMARY KEY (meta_id),
- KEY post_id (post_id),
- KEY meta_key (meta_key(191))
"""

def main():
    print("=" * 50)
    print("🤖 Welcome to SQL QA App (CLI + OpenAI + MySQL)")
    print("=" * 50)
    while True:
        question = input("\n📝 Apna sawal poochhein (exit ke liye 'q' dabayein): ").strip().lower()
        if(question=="q"):
            print("Exiting... Alvida!")
            break

        if not question:
            print("⚠️ Question required!")
            # continue

        print("\n⏳ Step 1: LLM schema padh kar SQL query generate kar raha hai...")

        # 1. Automatically SQL query generate karein
        sql_query = generate_sql_query(question, DATABASE_SCHEMA)
        print(f"🔍 Generated SQL Query: {sql_query}")

        print("\n⏳ Step 2: MySQL database se data fetch ho raha hai...")


        # MySQL se data fetch karein
        db_data = fetch_data_from_mysql(sql_query)

        if isinstance(db_data, dict) and "error" in db_data:
            print(f"❌ Database Error: {db_data['error']}")

        print(f"📊 Raw Data Fetched: {db_data}")

        # LLM se simple answer generate karwayein
        print("🧠 LLM generating response...")
        answer = generate_llm_response(str(question), str(db_data))
        
        # Token count
        tokens = count_tokens(answer)

        print("\n" + "-" * 40)
        print("💡 Answer:\n", answer)
        print(f"\n🔢 Tokens Used: {tokens}")
        print("-" * 40)

if __name__ == "__main__":
    main()