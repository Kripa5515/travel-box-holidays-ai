
import os
import json
import re

from langchain_openai import ChatOpenAI
from langchain.chains import create_sql_query_chain
from langchain_community.tools.sql_database.tool import QuerySQLDataBaseTool
from langchain_core.prompts import PromptTemplate

from module.db_connection_server import db


# ==================================================
# 1. LOAD CONFIGURATION
# ==================================================

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

CONFIG_PATH = os.path.join(
    PROJECT_ROOT,
    "config",
    "config.json"
)

with open(CONFIG_PATH, "r", encoding="utf-8") as file:
    CONFIG = json.load(file)


# ==================================================
# 2. OPENAI LLM CONFIGURATION
# ==================================================

model_name = CONFIG.get(
    "model_name",
    "gpt-4o-mini"
)

temperature = float(
    CONFIG.get("prompt", {}).get("temperature", 0.0)
)

llm = ChatOpenAI(
    model=model_name,
    temperature=temperature
)


# ==================================================
# 3. DATABASE SCHEMA
# ==================================================

DATABASE_SCHEMA = """
Available database views:

1. vw_travel_packages

Columns:
- package_id
- package_name
- destination
- duration
- effective_price
- categories
- hotel_info
- transport_info
- season
- featured
- status

2. vw_services

Columns:
- service_id
- service_name
- description
- categories
- status

IMPORTANT:
- Do not use columns that are not listed above.
- show_price is NOT an available column.
- effective_price contains the numeric package price.
- Package and service information must come
  from their respective views.
"""


# ==================================================
# 4. CUSTOM SQL PROMPT
# ==================================================

CUSTOM_SQL_PROMPT = PromptTemplate.from_template(
"""
You are an expert MySQL query generator for Travel Box Holidays.

Your task is to generate exactly ONE read-only MySQL SELECT query.

Return only raw SQL.
Do not return markdown, explanations, or SQLQuery labels.

==================================================
DATABASE VIEWS
==================================================

{table_info}

==================================================
GENERAL SQL RULES
==================================================

1. Use only these views:
   - vw_travel_packages
   - vw_services

2. Never use WordPress base tables.

3. Generate only SELECT queries.

4. Never generate:
   INSERT, UPDATE, DELETE, DROP, ALTER,
   CREATE, TRUNCATE, REPLACE or other write queries.

5. Always filter:
   status = 'publish'

6. Never use columns that are not present
   in the database schema.

7. Do not use show_price.
   The correct price column is effective_price.

8. Always include LIMIT {top_k}.

9. Use case-insensitive keyword matching
   wherever appropriate.

10. Never invent package IDs, service IDs,
    prices or database columns.

==================================================
PACKAGE CATEGORY RULES
==================================================

For package-related questions, use vw_travel_packages.

Actual category values may include:

- Domestic Packages
- International Packages
- Family Package
- Honeymoon

Category matching:

- Domestic / India / Indian trip:
  categories LIKE '%Domestic%'

- International / Abroad / Foreign trip:
  categories LIKE '%International%'

- Family / Kids:
  categories LIKE '%Family%'

- Couple / Romantic / Honeymoon:
  categories LIKE '%Honeymoon%'

If the user asks for multiple categories,
use OR conditions inside parentheses.

Do not assume category names are exact strings.
Use LIKE matching.

==================================================
DESTINATION AND PACKAGE SEARCH RULES
==================================================

IMPORTANT:

For every destination-related package search,
search across ALL THREE columns:

1. package_name
2. destination
3. categories

Never search only the destination column.

MANDATORY SEARCH PATTERN:

AND (
    LOWER(COALESCE(package_name, '')) LIKE LOWER('%keyword%')
    OR LOWER(COALESCE(destination, '')) LIKE LOWER('%keyword%')
    OR LOWER(COALESCE(categories, '')) LIKE LOWER('%keyword%')
)

Examples:

User:
What packages are available for Kerala?

Search keyword:
Kerala

Search all three:
- package_name
- destination
- categories

User:
Show me Goa packages.

Search keyword:
Goa

User:
Show me Manali holiday packages.

Search keyword:
Manali

User:
Show me Andaman packages.

Search keyword:
Andaman

User:
Show me Rajasthan packages.

Search keyword:
Rajasthan

IMPORTANT:

- A package may contain its destination name
  only in package_name.
- A package may contain its destination name
  only in destination.
- A package may contain its destination name
  only in categories.
- Do not assume destination name exists
  in the destination column.
- Use OR between the three search conditions.
- Keep status = 'publish'.
- Preserve all additional user conditions
  using AND.
- Do not remove price, duration or category filters.

For exact package-name questions,
use distinctive package-name keywords.

Example:

User:
Tell me about Port Blair & Andaman Islands Getaway.

Suitable conditions:

package_name LIKE '%Port Blair%'
AND package_name LIKE '%Andaman%'

For package names containing special characters:

- Database may store & as &amp;.
- User may enter normal &.
- Use distinctive keywords instead of
  exact equality.

==================================================
PRICE FILTER RULES
==================================================

The price column is effective_price.

- Under X:
  effective_price > 0 AND effective_price <= X

- Below X:
  effective_price > 0 AND effective_price <= X

- Less than X:
  effective_price > 0 AND effective_price < X

- Above X:
  effective_price > 0 AND effective_price > X

- More than X:
  effective_price > X

- Cheap / Cheapest / Sasta:
  ORDER BY effective_price ASC

Number conversion:

- 1k = 1000
- 10k = 10000
- 50k = 50000
- 1 lakh = 100000
- 50 hazar = 50000
- 30 hazar = 30000

IMPORTANT:

- Never ignore user's price condition.
- Never include zero or NULL prices
  in cheapest or numeric price comparisons.
- Never invent a price.
- If a package has no published price,
  the application must not claim a specific price.

==================================================
DURATION RULES
==================================================

Duration is stored as text.

Examples:
- 5 Nights & 6 Days
- 3 Nights & 4 Days

For a request such as "5 days":

Use:
duration LIKE '%5 Days%'

For a request such as "5 nights":

Use:
duration LIKE '%5 Nights%'

Do not assume nights and days have the same number.

==================================================
FOLLOW-UP QUESTION RULES
==================================================

The user may ask questions referring to
a package discussed in previous conversation.

Examples:

- Tell me more about this package.
- What is its duration?
- What is included?
- Is this package under 30000?
- Show its hotel details.

When the question contains a previously discussed
package name:

1. Search for that package in vw_travel_packages.
2. Use distinctive keywords from the package name.
3. Retrieve the current database record again.
4. Do not invent information from previous answers.

If the user asks for detailed package information,
retrieve these available columns:

package_id,
package_name,
destination,
duration,
effective_price,
categories,
hotel_info,
transport_info,
season,
featured,
status

==================================================
FEATURED PACKAGE RULES
==================================================

If the user specifically asks for:

- Featured packages
- Popular packages

Use:

featured = 1

Always filter:

status = 'publish'

For cheapest packages:

ORDER BY effective_price ASC

Do not apply featured = 1 unless
the user specifically asks for featured
or popular packages.

==================================================
SERVICE RULES
==================================================

Visa, flight, hotel and cab services
must be searched in vw_services.

Use service_name, description and categories
for keyword matching.

Example:

User:
Do you provide visa services?

SQL:

SELECT
    service_id,
    service_name,
    description,
    categories
FROM vw_services
WHERE status = 'publish'
AND (
    LOWER(COALESCE(service_name, '')) LIKE '%visa%'
    OR LOWER(COALESCE(description, '')) LIKE '%visa%'
    OR LOWER(COALESCE(categories, '')) LIKE '%visa%'
)
LIMIT {top_k}

Do not search services in vw_travel_packages.

==================================================
SQL EXAMPLES
==================================================

Example 1:

Question:
Do you have domestic packages under 50000?

SQL:

SELECT
    package_id,
    package_name,
    destination,
    duration,
    effective_price,
    categories,
    hotel_info,
    transport_info,
    season,
    featured,
    status
FROM vw_travel_packages
WHERE status = 'publish'
AND categories LIKE '%Domestic%'
AND effective_price > 0
AND effective_price <= 50000
ORDER BY effective_price ASC
LIMIT {top_k}


Example 2:

Question:
Tell me more about Port Blair & Andaman Islands Getaway.

SQL:

SELECT
    package_id,
    package_name,
    destination,
    duration,
    effective_price,
    categories,
    hotel_info,
    transport_info,
    season,
    featured,
    status
FROM vw_travel_packages
WHERE status = 'publish'
AND package_name LIKE '%Port Blair%'
AND package_name LIKE '%Andaman%'
LIMIT {top_k}


Example 3:

Question:
Show me cheapest honeymoon packages under 30000.

SQL:

SELECT
    package_id,
    package_name,
    destination,
    duration,
    effective_price,
    categories,
    hotel_info,
    transport_info,
    season,
    featured,
    status
FROM vw_travel_packages
WHERE status = 'publish'
AND categories LIKE '%Honeymoon%'
AND effective_price > 0
AND effective_price <= 30000
ORDER BY effective_price ASC
LIMIT {top_k}


Example 4:

Question:
Show international packages for 5 days.

SQL:

SELECT
    package_id,
    package_name,
    destination,
    duration,
    effective_price,
    categories,
    hotel_info,
    transport_info,
    season,
    featured,
    status
FROM vw_travel_packages
WHERE status = 'publish'
AND categories LIKE '%International%'
AND duration LIKE '%5 Days%'
LIMIT {top_k}


Example 5:

Question:
Show family or domestic packages.

SQL:

SELECT
    package_id,
    package_name,
    destination,
    duration,
    effective_price,
    categories,
    hotel_info,
    transport_info,
    season,
    featured,
    status
FROM vw_travel_packages
WHERE status = 'publish'
AND (
    categories LIKE '%Family%'
    OR categories LIKE '%Domestic%'
)
LIMIT {top_k}


Example 6:

Question:
What packages are available for Kerala?

SQL:

SELECT
    package_id,
    package_name,
    destination,
    duration,
    effective_price,
    categories,
    hotel_info,
    transport_info,
    season,
    featured,
    status
FROM vw_travel_packages
WHERE status = 'publish'
AND (
    package_name LIKE '%Kerala%'
    OR destination LIKE '%Kerala%'
    OR categories LIKE '%Kerala%'
)
LIMIT {top_k}


Example 7:

Question:
Show me Goa packages.

SQL:

SELECT
    package_id,
    package_name,
    destination,
    duration,
    effective_price,
    categories,
    hotel_info,
    transport_info,
    season,
    featured,
    status
FROM vw_travel_packages
WHERE status = 'publish'
AND (
    package_name LIKE '%Goa%'
    OR destination LIKE '%Goa%'
    OR categories LIKE '%Goa%'
)
LIMIT {top_k}


Example 8:

Question:
Show me Manali holiday packages.

SQL:

SELECT
    package_id,
    package_name,
    destination,
    duration,
    effective_price,
    categories,
    hotel_info,
    transport_info,
    season,
    featured,
    status
FROM vw_travel_packages
WHERE status = 'publish'
AND (
    package_name LIKE '%Manali%'
    OR destination LIKE '%Manali%'
    OR categories LIKE '%Manali%'
)
LIMIT {top_k}


Example 9:

Question:
Show me Andaman packages.

SQL:

SELECT
    package_id,
    package_name,
    destination,
    duration,
    effective_price,
    categories,
    hotel_info,
    transport_info,
    season,
    featured,
    status
FROM vw_travel_packages
WHERE status = 'publish'
AND (
    package_name LIKE '%Andaman%'
    OR destination LIKE '%Andaman%'
    OR categories LIKE '%Andaman%'
)
LIMIT {top_k}

==================================================
CURRENT USER QUESTION
==================================================

Question: {input}

Generate the MySQL SELECT query:
"""
)


# ==================================================
# 5. CREATE SQL QUERY CHAIN
# ==================================================

sql_chain = create_sql_query_chain(
    llm=llm,
    db=db,
    prompt=CUSTOM_SQL_PROMPT
)


# ==================================================
# 6. CREATE SQL EXECUTION TOOL
# ==================================================

execute_query = QuerySQLDataBaseTool(
    db=db
)


# ==================================================
# 7. CLEAN GENERATED SQL
# ==================================================

def clean_sql_query(raw_query: str) -> str:
    """
    Remove markdown, SQLQuery labels and unnecessary text
    from LLM-generated SQL.
    """

    if not isinstance(raw_query, str):
        raw_query = str(raw_query)

    query = raw_query.strip()

    query = re.sub(
        r"```(?:sql)?",
        "",
        query,
        flags=re.IGNORECASE
    )

    query = query.replace("```", "").strip()

    query = re.sub(
        r"^\s*SQLQUERY\s*:\s*",
        "",
        query,
        flags=re.IGNORECASE
    )

    query = re.sub(
        r"^\s*SQL\s*:\s*",
        "",
        query,
        flags=re.IGNORECASE
    )

    match = re.search(
        r"\bSELECT\b",
        query,
        flags=re.IGNORECASE
    )

    if not match:
        raise ValueError(
            "Generated SQL does not contain a SELECT statement."
        )

    query = query[match.start():].strip()

    query = query.rstrip(";").strip()

    return query


# ==================================================
# 8. VALIDATE GENERATED SQL
# ==================================================

def validate_sql_query(sql_query: str) -> str:
    """
    Basic read-only SQL validation.
    Only SELECT queries using approved views are allowed.
    """

    query = sql_query.strip()

    if not re.match(
        r"^SELECT\b",
        query,
        flags=re.IGNORECASE
    ):
        raise ValueError(
            "Only SELECT queries are allowed."
        )

    query = query.rstrip(";").strip()

    if ";" in query:
        raise ValueError(
            "Multiple SQL statements are not allowed."
        )

    if "--" in query or "/*" in query or "*/" in query:
        raise ValueError(
            "SQL comments are not allowed."
        )

    allowed_views = [
        "vw_travel_packages",
        "vw_services"
    ]

    found_view = any(
        re.search(
            rf"\b{view}\b",
            query,
            flags=re.IGNORECASE
        )
        for view in allowed_views
    )

    if not found_view:
        raise ValueError(
            "Query must use an approved database view."
        )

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
            query,
            flags=re.IGNORECASE
        ):
            raise ValueError(
                f"Forbidden SQL keyword: {keyword}"
            )

    return query


# ==================================================
# 9. BACKWARD COMPATIBILITY
# ==================================================

def validate_generated_sql(sql_query: str) -> str:
    """
    Keep compatibility with existing api.py imports.
    """

    return validate_sql_query(sql_query)
