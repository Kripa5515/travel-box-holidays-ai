# ✈️ Travel Box Holidays – AI-Powered Travel Assistant

An AI-powered conversational travel assistant built using Python, LangChain, OpenAI, Google Gemini, Text-to-SQL, RAG, FAISS, MySQL, FastAPI, and Streamlit.

The application allows users to explore travel packages, search services, check package prices, and retrieve travel terms and conditions using natural language.

---

## 📌 Project Overview

Travel Box Holidays AI Assistant combines Text-to-SQL and Retrieval-Augmented Generation (RAG) to provide intelligent travel-related assistance.

It uses:

- MySQL to retrieve structured travel package and service information.
- LangChain and LLMs to understand natural-language questions and generate responses.
- FAISS to retrieve relevant information from PDF-based terms and conditions.
- FastAPI to expose backend functionality through REST APIs.
- Streamlit to provide an interactive conversational interface.

Users can ask questions in English or Hindi without writing SQL queries or manually searching documents.

## 🚀 Key Features

- Natural-language interaction in English and Hindi.
- AI-powered Text-to-SQL query generation.
- Search holiday packages by destination.
- Filter packages by price, duration, and category.
- Retrieve travel services from MySQL.
- RAG-based terms and conditions retrieval.
- PDF document indexing using FAISS.
- Context-aware conversational responses.
- SQL query validation and guardrails.
- OpenAI and Google Gemini integrations.
- FastAPI REST API backend.
- Interactive Streamlit chat interface.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core programming language |
| LangChain | LLM orchestration |
| OpenAI API | AI response generation |
| Google Gemini API | Alternative LLM integration |
| Text-to-SQL | Natural-language database querying |
| RAG | Document-based knowledge retrieval |
| FAISS | Vector similarity search |
| MySQL | Travel package and service database |
| FastAPI | Backend REST API |
| Streamlit | Frontend chat interface |
| PyPDF | PDF processing |
| Tiktoken | Token counting |
| Git & GitHub | Version control |

## 🏗️ Project Architecture

text
                 User
                   |
                   v
           Streamlit Frontend
                   |
                   v
             FastAPI Backend
                   |
                   v
           Question Processing
                   |
          +--------+--------+
          |                 |
          v                 v
      Text-to-SQL        RAG Retrieval
          |                 |
          v                 v
        MySQL             FAISS
          |                 |
          v                 v
    Package/Service     Policy PDFs
       Results          & Documents
          |                 |
          +--------+--------+
                   |
                   v
             LLM Response
                   |
                   v
           Conversational Answer


## 📂 Project Structure

text
travel-box-holidays-ai/
│
├── app/
│   ├── api.py
│   └── main.py
│
├── module/
│   ├── sql_executor.py
│   ├── retrieval.py
│   ├── guardrails.py
│   ├── db_connection_server.py
│   ├── policy_indexer.py
│   ├── policy_retriever.py
│   ├── weather.py
│   ├── planner.py
│   ├── summarizer.py
│   └── token.py
│
├── config/
│   └── config.example.json
│
├── data/
│   ├── terms_conditions/
│   │   └── general/
│   │       ├── general_package_terms.pdf
│   │       └── general_services_terms.pdf
│   │
│   └── faiss/
│
├── database/
│   └── travel_box_holidays.sql
│
├── streamlit_app.py
├── requirements.txt
├── .env.example
├── .python-version
├── .gitignore
└── README.md


*Note: The structure above describes the intended repository layout. Some files or folders may be added as the project evolves.*

## ⚙️ Prerequisites

Before starting, install:

1. Python 3.12
2. MySQL Server 8.x
3. MySQL Workbench or phpMyAdmin
4. Git
5. VS Code (recommended)

You will also need:

- OpenAI API key
- Google Gemini API key (if using Gemini)
- A locally running MySQL database

## 📥 1. Clone the Repository

Open in PowerShell or terminal:
git clone https://github.com/Kripa5515/travel-box-holidays-ai.git

cd travel-box-holidays-ai

## 🐍 2. Create Python Virtual Environment
Create the virtual environment:
python -m venv myenv


Activate it:
.\myenv\Scripts\Activate.ps1

Verify Python version:
python --version

Expected:
Python 3.12.x

## 📦 3. Install Dependencies
Upgrade pip:
python -m pip install --upgrade pip

Install project dependencies:
pip install -r requirements.txt

## 🗄️ 4. Database Setup
The project uses MySQL to store travel package and service information.

### Step 1: Download the SQL database
Download the database backup from the repository:
database/travel_box_holidays.sql

### Step 2: Create a MySQL database

Open MySQL Workbench or phpMyAdmin.

Create a database:
CREATE DATABASE travel_box_holidays;
USE travel_box_holidays;

### Step 3: Import SQL backup
Using MySQL command line:
mysql -u root -p travel_box_holidays < database\travel_box_holidays.sql

Enter your MySQL password when prompted.
Alternatively, import the SQL file through MySQL Workbench or phpMyAdmin.

### Step 4: Verify database objects
Check imported tables:
SHOW TABLES;
Verify the application views:

sql
SELECT * FROM vw_travel_packages LIMIT 5;

SELECT * FROM vw_services LIMIT 5;

The database backup should include the required base tables, sample data, and application views.

## 🔐 5. Environment Configuration

Create a local environment configuration file.

Copy:
Copy-Item .env.example config\.env


Configure your credentials according to the environment variable names used by the project.
Example:

env
OPENAI_API_KEY=your_openai_api_key

DB_ENV=server

SERVER_DB_HOST=localhost
SERVER_DB_PORT=3306
SERVER_DB_USER=root
SERVER_DB_PASSWORD=your_mysql_password
SERVER_DB_NAME=travel_box_holidays


Important:

- Replace placeholder values with your own credentials.
- Never upload API keys or database passwords to GitHub.
- Keep your `.env` file private.
- Check `module/db_connection_server.py` for the exact environment variable names expected by the application.

If you use Google Gemini, configure its API key according to your project's existing configuration.

## 📚 6. Configure RAG Documents

The application uses PDF documents as a knowledge source for travel terms and conditions.

Place the required PDFs inside:

text
data/terms_conditions/general/

Expected documents:
general_package_terms.pdf
general_services_terms.pdf

These documents provide information related to:

- Holiday package terms and conditions.
- Cancellation and refund conditions.
- Booking amendments.
- General travel service conditions.

Use only documents that you are authorized to access and distribute.

## 🧠 7. Build FAISS Vector Index

After configuring the API credentials and PDF documents, execute:
python -m module.policy_indexer


This command processes the PDF documents, creates text chunks, generates embeddings, and stores the vector index.

The index is stored under:
data/faiss/policy_index/

The application uses this index for semantic retrieval of relevant policy information.

## ⚡ 8. Run FastAPI Backend

Open Terminal 1.

Activate the environment:
.\myenv\Scripts\Activate.ps1


Start the FastAPI server:
python -m uvicorn app.api:app --reload


Backend URL:
http://127.0.0.1:8000


Swagger API documentation:
http://127.0.0.1:8000/docs

Use the Swagger interface to test the available API endpoints.

## 💬 9. Run Streamlit Frontend

Open Terminal 2.

Activate the environment:
.\myenv\Scripts\Activate.ps1


Run:
streamlit run streamlit_app.py

Open the application:
http://localhost:8501

Make sure the FastAPI backend is running before sending chat requests.

## 🧪 10. Sample Questions to Test

Try the following questions in the chat interface:

### Travel Packages
question : 
1. Show me all available holiday packages.

2. What packages are available for Kerala?

3. Show me Goa holiday packages.

4. Find packages under 30000.

5. Show me packages for 5 nights and 6 days.


### Travel Services
question : 

1. What travel services do you provide?

2. Do you provide visa assistance?


### Terms and Conditions

question:
1. What is the cancellation policy?

2. What happens if I cancel my holiday package?

3. Can I modify my booking?


### Follow-up Questions

question:

1. Show me Kerala packages.

2. What is the price?

3.What is included in this package?


## 🔒 Security and Data Handling

- API keys must be stored in environment variables.
- Database credentials must never be committed to GitHub.
- Only read-only SQL operations should be permitted for chatbot database access.
- SQL queries should be validated before execution.
- Business contact information and package prices must not be fabricated.
- Company-specific policies should be answered using retrieved documents.
- Use sanitized sample database data in publicly distributed SQL backups.

## 🚀 Deployment

The application supports separate frontend and backend deployment.

| Component | Platform |
|---|---|
| Frontend | Streamlit Community Cloud |
| Backend | Railway |
| Database | MySQL |
| Vector Index | FAISS |

Deployment configuration and required environment variables may differ from local development.

## 🔮 Future Enhancements

- LangGraph-based agentic workflow.
- Multi-agent travel planning.
- Advanced query routing.
- Improved retrieval and reranking.
- Session-based conversation management.
- Booking workflow integration.
- Production monitoring and observability.

## 👨‍💻 Author

Kripa Shankar Kumar

GitHub: [Kripa5515](https://github.com/Kripa5515)

Project: [Travel Box Holidays AI Assistant](https://github.com/Kripa5515/travel-box-holidays-ai)

---

## ⭐ Support

If you find this project useful, consider giving the repository a star.

Contributions, suggestions, and feedback are welcome.
