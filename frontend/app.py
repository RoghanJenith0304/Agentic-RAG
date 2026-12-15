
import streamlit as st
import requests

# -----------------------------
# CONFIGURATION
# -----------------------------

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Agentic RAG Assistant",
    page_icon="🤖",
    layout="wide"
)

# -----------------------------
# SESSION STATE
# -----------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# SIDEBAR
# -----------------------------

st.sidebar.title("🤖 Agentic RAG")

st.sidebar.caption("Local Multi-Agent AI Assistant")

st.sidebar.divider()

st.sidebar.subheader("Backend Status")

try:
    health_response = requests.get(
        f"{API_URL}/health",
        timeout=3
    )

    if health_response.status_code == 200:
        st.sidebar.success("API Connected")
    else:
        st.sidebar.error("API Unavailable")

except requests.exceptions.RequestException:
    st.sidebar.error("API Disconnected")

st.sidebar.divider()

st.sidebar.subheader("Available Agents")

st.sidebar.markdown("""
- 📄 DOCUMENT
- 🗄️ SQL
- 🍃 MONGODB
- 💬 GENERAL
""")

st.sidebar.divider()

if st.sidebar.button("🗑️ Clear Chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

st.sidebar.caption("Powered by LangGraph + Ollama")

# -----------------------------
# MAIN CHAT INTERFACE
# -----------------------------

st.title("🤖 Agentic RAG Assistant")

st.write(
    "Ask questions about your documents, "
    "SQLite database, MongoDB, or general topics."
)

st.divider()

# -----------------------------
# CHAT INPUT
# -----------------------------

prompt = st.chat_input("Ask your question...")

if prompt:

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    try:
        response = requests.post(
            f"{API_URL}/ask",
            json={"question": prompt},
            timeout=300
        )

        response.raise_for_status()

        result = response.json()

        st.session_state.messages.append({
            "role": "assistant",
            "content": result.get("answer", "No answer returned."),
            "agent": result.get("agent", "unknown"),
            "verification": result.get("verification", ""),
            "sources": result.get("sources", [])
        })

    except requests.exceptions.RequestException as error:

        st.session_state.messages.append({
            "role": "assistant",
            "content": f"API request failed: {error}",
            "agent": "error",
            "verification": "",
            "sources": []
        })

# -----------------------------
# DISPLAY CHAT HISTORY
# -----------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            agent = message.get("agent", "unknown").upper()

            st.divider()

            st.caption(f"Selected Agent: {agent}")

            verification = message.get("verification", "")

            if verification:
                if verification == "SUPPORTED":
                    st.success("Verification: SUPPORTED")
                elif verification == "UNSUPPORTED":
                    st.warning("Verification: UNSUPPORTED")
                else:
                    st.caption(f"Verification: {verification}")

            sources = message.get("sources", [])

            if sources:
                with st.expander("📚 Retrieved Sources"):
                    for source in sources:
                        filename = source.get("source", "Unknown")
                        page = source.get("page", "N/A")

                        st.write(
                            f"📄 {filename} | Page: {page}"
                        )
