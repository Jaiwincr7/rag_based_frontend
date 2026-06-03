import streamlit as st
import requests

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="Security AI Chatbot",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Security RAG Chatbot")

# -----------------------------
# Sidebar
# -----------------------------
model_choice = st.sidebar.radio(
    "Select Knowledge Base:",
    ["OWASP", "MITRE ATT&CK"]
)

st.sidebar.markdown("---")
st.sidebar.write(
    "This bot retrieves answers using RAG (Retrieval-Augmented Generation)."
)

# -----------------------------
# Initialize Separate Histories
# -----------------------------
if "owasp_messages" not in st.session_state:
    st.session_state.owasp_messages = []

if "mitre_messages" not in st.session_state:
    st.session_state.mitre_messages = []

# Select active chat history
messages = (
    st.session_state.owasp_messages
    if model_choice == "OWASP"
    else st.session_state.mitre_messages
)

# -----------------------------
# Quick Questions
# -----------------------------
st.sidebar.markdown("### 💡 Quick Questions")

if model_choice == "OWASP":
    default_questions = [
        "What is SQL Injection?",
        "Explain Cross Site Scripting (XSS)",
        "What is Broken Access Control?",
        "How can I prevent CSRF attacks?"
    ]
else:
    default_questions = [
        "What is T1566 Phishing?",
        "Explain Credential Access tactics",
        "Keylogging techniques",
        "What is the MITRE ATT&CK framework?"
    ]

selected_question = None

for q in default_questions:
    if st.sidebar.button(q, use_container_width=True):
        selected_question = q

# -----------------------------
# Display Chat History
# -----------------------------
for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -----------------------------
# Chat Input
# -----------------------------
user_prompt = st.chat_input(
    "Ask about a vulnerability, attack technique, or threat..."
)

prompt = selected_question if selected_question else user_prompt

# -----------------------------
# Process Query
# -----------------------------
if prompt:

    # Show User Message
    with st.chat_message("user"):
        st.markdown(prompt)

    messages.append({
        "role": "user",
        "content": prompt
    })

    # Backend URL
    api_url = "https://rag-based-model.onrender.com"

    if model_choice == "OWASP":
        endpoint = f"{api_url}/askowasp"
    else:
        endpoint = f"{api_url}/askmitre"

    # Call API
    try:
        with st.spinner(
            f"Consulting {model_choice} knowledge base..."
        ):
            response = requests.post(
                endpoint,
                json={"query": prompt},
                timeout=60
            )

        if response.status_code == 200:
            data = response.json()
            bot_answer = data.get(
                "answer",
                "No answer received."
            )
        else:
            bot_answer = (
                f"Error: {response.status_code}\n\n"
                f"{response.text}"
            )

    except requests.exceptions.ConnectionError:
        bot_answer = (
            "❌ Could not connect to backend.\n\n"
            "Check whether your FastAPI service is running."
        )

    except requests.exceptions.Timeout:
        bot_answer = (
            "⏳ Request timed out. "
            "The backend took too long to respond."
        )

    except Exception as e:
        bot_answer = f"❌ Error: {str(e)}"

    # Show Assistant Message
    with st.chat_message("assistant"):
        st.markdown(bot_answer)

    messages.append({
        "role": "assistant",
        "content": bot_answer
    })

# -----------------------------
# Clear Chat Button
# -----------------------------
st.sidebar.markdown("---")

if st.sidebar.button("🗑️ Clear Current Chat"):
    if model_choice == "OWASP":
        st.session_state.owasp_messages = []
    else:
        st.session_state.mitre_messages = []

    st.rerun()