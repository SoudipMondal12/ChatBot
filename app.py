import streamlit as st
import os
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv

# ---------------------------------------------------------
# Page Setup
# ---------------------------------------------------------
st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="🤖",
    layout="centered"
)

load_dotenv()

# ---------------------------------------------------------
# Sidebar Controls
# ---------------------------------------------------------
with st.sidebar:
    st.title("⚙️ Model Settings")
    
    # Check for token in .env or allow user input
    env_token = os.getenv("HUGGINGFACEHUB_API_TOKEN", "")
    hf_token = st.text_input(
        "Hugging Face API Token:",
        value=env_token,
        type="password",
        help="Must start with 'hf_'"
    )
    
    repo_id = st.selectbox(
        "Select Model:",
        options=[
            "openai/gpt-oss-120b"
        ],
        index=0
    )
    
    temperature = st.slider(
        "Temperature",
        min_value=0.01,
        max_value=1.0,
        value=0.7,
        step=0.05
    )
    
    max_new_tokens = st.slider(
        "Max Output Tokens",
        min_value=64,
        max_value=1024,
        value=256,
        step=64
    )
    
    st.divider()
    
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ---------------------------------------------------------
# Model Loader
# ---------------------------------------------------------
@st.cache_resource(show_spinner=False)
def get_chat_model(model_name: str, token: str, temp: float, max_tokens: int):
    llm = HuggingFaceEndpoint(
        repo_id=model_name,
        task="text-generation",
        huggingfacehub_api_token=token,
        temperature=temp,
        max_new_tokens=max_tokens,
    )
    return ChatHuggingFace(llm=llm)

# ---------------------------------------------------------
# Main Chat UI
# ---------------------------------------------------------
st.title("💬MindForge")
st.caption(f"Currently active model: `{repo_id}`")

# Initialize conversation history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Render previous chat history
for msg in st.session_state.messages:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.markdown(msg.content)

# Process user prompt
if prompt := st.chat_input("Type your message here..."):
    # Token validation
    if not hf_token or not hf_token.startswith("hf_"):
        st.error("Please enter a valid Hugging Face API token (starts with `hf_`) in the sidebar.")
    else:
        # Save and display user message
        st.session_state.messages.append(HumanMessage(content=prompt))
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate and display model response
        with st.chat_message("assistant"):
            with st.spinner("Generating answer..."):
                try:
                    chat_model = get_chat_model(repo_id, hf_token, temperature, max_new_tokens)
                    response = chat_model.invoke(st.session_state.messages)
                    response_text = response.content
                    st.markdown(response_text)
                    st.session_state.messages.append(AIMessage(content=response_text))
                except Exception as error:
                    st.error(f"Execution Error: {error}")

st.markdown(
    """
    <div style="text-align: center; color: gray; font-size: 13px; margin-top: 50px;">
        Created by <b>Soudip Mondal</b>
    </div>
    """,
    unsafe_allow_html=True
)                    