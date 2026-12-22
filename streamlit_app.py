import streamlit as st
import requests

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Travel Box Holidays AI",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# 2. CONFIGURATION
# ==================================================

DEFAULT_API_URL = "http://127.0.0.1:8000"
CHAT_ENDPOINT = "/api/v1/chat"

# ==================================================
# 3. MODERN CUSTOM CSS
# ==================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.stApp {
    background-color: #F4F7FB;
}

/* Remove extra top padding */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1050px;
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0B132B 0%, #111C3D 100%);
    border-right: 1px solid #1E293B;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] li,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stCaption {
    color: #E2E8F0 !important;
}

/* Fix Sidebar Input Text Visibility */
section[data-testid="stSidebar"] input {
    color: #0F172A !important;
    background-color: #FFFFFF !important;
    border-radius: 8px !important;
    font-weight: 500;
}

/* Fix Sidebar Buttons */
section[data-testid="stSidebar"] .stButton button {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1rem !important;
    transition: all 0.2s ease !important;
}

section[data-testid="stSidebar"] .stButton button:hover {
    background-color: #1D4ED8 !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35);
}

/* Main Header Card */
.hero-header {
    background: linear-gradient(135deg, #0B132B 0%, #1E3A8A 60%, #2563EB 100%);
    padding: 30px 36px;
    border-radius: 20px;
    margin-bottom: 24px;
    box-shadow: 0 12px 28px rgba(15, 23, 42, 0.12);
    position: relative;
    overflow: hidden;
}

.hero-badge {
    display: inline-block;
    background: rgba(255, 255, 255, 0.15);
    backdrop-filter: blur(8px);
    color: #DBEAFE;
    font-size: 12px;
    font-weight: 600;
    padding: 5px 12px;
    border-radius: 999px;
    margin-bottom: 12px;
    letter-spacing: 0.4px;
}

.hero-header h1 {
    color: #FFFFFF;
    font-size: 32px;
    font-weight: 800;
    margin: 0 0 8px 0;
    letter-spacing: -0.5px;
}

.hero-header p {
    color: #E2E8F0;
    font-size: 15px;
    margin: 0;
    max-width: 680px;
    line-height: 1.6;
}

/* Welcome Section */
.welcome-box {
    text-align: center;
    padding: 32px 20px 20px 20px;
    background: #FFFFFF;
    border-radius: 20px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
    margin-bottom: 24px;
}

.welcome-icon {
    font-size: 48px;
    margin-bottom: 10px;
}

.welcome-title {
    color: #0F172A;
    font-size: 26px;
    font-weight: 800;
    margin: 0 0 8px 0;
}

.welcome-subtitle {
    color: #64748B;
    font-size: 15px;
    margin: 0;
}

/* Suggestion Buttons (Main Area) */
div[data-testid="stHorizontalBlock"] .stButton button {
    background-color: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 12px !important;
    padding: 14px 16px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    text-align: left !important;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03) !important;
    transition: all 0.2s ease !important;
}

div[data-testid="stHorizontalBlock"] .stButton button:hover {
    border-color: #2563EB !important;
    color: #2563EB !important;
    background-color: #EFF6FF !important;
    transform: translateY(-2px);
    box-shadow: 0 6px 14px rgba(37, 99, 235, 0.12) !important;
}

/* Chat Messages */
div[data-testid="stChatMessage"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 16px 20px;
    margin-bottom: 14px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
}

/* Footer */
.footer-text {
    text-align: center;
    color: #64748B;
    font-size: 12px;
    padding: 28px 0 10px 0;
    line-height: 1.7;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# 4. SESSION STATE
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "api_url" not in st.session_state:
    st.session_state.api_url = DEFAULT_API_URL

if "last_metadata" not in st.session_state:
    st.session_state.last_metadata = None

# ==================================================
# 5. API FUNCTIONS
# ==================================================

def check_api_connection(api_url):
    try:
        response = requests.get(f"{api_url.rstrip('/')}/health", timeout=5)
        return response.status_code == 200
    except requests.RequestException:
        return False


def send_message_to_api(question, api_url):
    endpoint = api_url.rstrip("/") + CHAT_ENDPOINT
    payload = {"question": question}
    response = requests.post(endpoint, json=payload, timeout=120)
    response.raise_for_status()
    return response.json()

# ==================================================
# 6. SIDEBAR
# ==================================================

with st.sidebar:
    st.markdown("""
<div style="text-align:center; padding:12px 0;">
<div style="font-size:44px;">✈️</div>
<h2 style="margin:6px 0 2px 0; color:#FFFFFF;">Travel Box</h2>
<p style="font-size:12px; color:#94A3B8; margin:0;">AI Travel Assistant</p>
</div>
""", unsafe_allow_html=True)

    st.divider()
    st.markdown("### ⚙️ Backend Settings")

    api_url = st.text_input("FastAPI Base URL", value=st.session_state.api_url)
    st.session_state.api_url = api_url

    if st.button("🔌 Check API Connection", use_container_width=True):
        if check_api_connection(api_url):
            st.success("FastAPI connected successfully!")
        else:
            st.error("Unable to connect to FastAPI.")

    st.divider()
    st.markdown("### 💬 Conversation")

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.last_metadata = None
        st.rerun()

    st.caption(f"Messages: {len(st.session_state.messages)}")

    st.divider()
    st.markdown("### 🧠 AI Capabilities")

    st.markdown("""
- 📦 Holiday Packages
- 🏨 Travel Services
- 📚 Terms & Conditions
- 🔎 RAG Knowledge Retrieval
- 🗄️ MySQL Text-to-SQL
- 🌦️ Weather Information
- 💬 Conversational AI
""")

    st.divider()
    st.markdown("""
<div style="font-size:11px; color:#94A3B8; text-align:center; line-height:1.5;">
Powered by Python, LangChain, OpenAI,<br>FastAPI, MySQL &amp; FAISS
</div>
""", unsafe_allow_html=True)

# ==================================================
# 7. MAIN HEADER
# ==================================================

st.markdown("""
<div class="hero-header">
<div class="hero-badge">✨ AI-POWERED TRAVEL CONCIERGE</div>
<h1>✈️ Travel Box Holidays</h1>
<p>Explore curated destinations, discover holiday packages, check live weather, and get instant answers on bookings and policies.</p>
</div>
""", unsafe_allow_html=True)

# ==================================================
# 8. WELCOME SCREEN
# ==================================================

if not st.session_state.messages:
    st.markdown("""
<div class="welcome-box">
<div class="welcome-icon">🌍</div>
<div class="welcome-title">Where would you like to travel?</div>
<div class="welcome-subtitle">Ask me about holiday packages, travel services, booking conditions, or destinations.</div>
</div>
""", unsafe_allow_html=True)

    st.markdown("#### 💡 Quick Prompts")

    suggestions = [
        "📦 Show me all available holiday packages.",
        "🌴 What packages are available for Kerala?",
        "🏖️ Show me Goa packages.",
        "📜 What are the cancellation conditions for holiday packages?",
        "🛂 Do you provide visa assistance?",
        "🌦️ What is the weather in Delhi?"
    ]

    columns = st.columns(2)
    for index, suggestion in enumerate(suggestions):
        with columns[index % 2]:
            if st.button(suggestion, key=f"suggestion_{index}", use_container_width=True):
                # Remove leading emoji for cleaner API prompt
                st.session_state.pending_question = suggestion.split(" ", 1)[1]
                st.rerun()

# ==================================================
# 9. DISPLAY CHAT HISTORY
# ==================================================

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant" and message.get("metadata"):
            metadata = message["metadata"]
            with st.expander("🔍 Response Details"):
                c1, c2 = st.columns(2)
                with c1:
                    st.write("**Question Type:**", metadata.get("question_type", "N/A"))
                    st.write("**Category:**", metadata.get("category", "N/A"))
                    st.write("**Tokens Used:**", metadata.get("tokens_used", "N/A"))
                with c2:
                    st.write("**Policy Retrieved:**", metadata.get("policy_retrieved", False))
                    st.write("**Policy Types:**", metadata.get("policy_types", []))

# ==================================================
# 10. PROCESS USER QUESTION
# ==================================================

user_question = st.chat_input("Ask anything about holiday packages or travel services...")

if "pending_question" in st.session_state:
    user_question = st.session_state.pending_question
    del st.session_state.pending_question

if user_question:
    st.session_state.messages.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.markdown(user_question)

    with st.chat_message("assistant"):
        with st.spinner("Travel Box AI is thinking..."):
            try:
                api_response = send_message_to_api(user_question, st.session_state.api_url)

                if api_response.get("status") != "success":
                    answer = api_response.get("answer", "Sorry, I could not process your request.")
                else:
                    answer = api_response.get("answer", "Sorry, no response was generated.")

                st.markdown(answer)

                metadata = {
                    "question_type": api_response.get("question_type"),
                    "category": api_response.get("category"),
                    "policy_types": api_response.get("policy_types", []),
                    "policy_retrieved": api_response.get("policy_retrieved", False),
                    "tokens_used": api_response.get("tokens_used")
                }

                with st.expander("🔍 Response Details"):
                    c1, c2 = st.columns(2)
                    with c1:
                        st.write("**Question Type:**", metadata["question_type"])
                        st.write("**Category:**", metadata["category"])
                        st.write("**Tokens Used:**", metadata["tokens_used"])
                    with c2:
                        st.write("**Policy Retrieved:**", metadata["policy_retrieved"])
                        st.write("**Policy Types:**", metadata["policy_types"])

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "metadata": metadata
                })

            except requests.exceptions.ConnectionError:
                answer = "⚠️ Unable to connect to the Travel Box AI backend. Please make sure FastAPI is running."
                st.error(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})

            except requests.exceptions.Timeout:
                answer = "⏳ The request took too long. Please try again."
                st.warning(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})

            except requests.exceptions.HTTPError as error:
                answer = f"⚠️ API Error: {error}"
                st.error(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})

            except Exception as error:
                answer = f"⚠️ Something went wrong: {str(error)}"
                st.error(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})

# ==================================================
# 11. FOOTER
# ==================================================

st.markdown("""
<div class="footer-text">
<strong>Travel Box Holidays AI Assistant</strong><br>
Explore the World. Create Unforgettable Memories.
</div>
""", unsafe_allow_html=True)