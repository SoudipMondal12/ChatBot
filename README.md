# 🤖 MindForge — AI Chat Assistant

MindForge is a web-based AI chat assistant built with **Streamlit**, **LangChain**, and **Hugging Face**. It provides an interactive conversational interface where users can communicate with a Hugging Face-powered language model and customize model generation parameters in real time.

The application currently uses `openai/gpt-oss-120b` via the Hugging Face Inference API.

---

## ✨ Features

- 💬 **Interactive AI Chat Interface:** Clean, modern conversational UI.
- 🤗 **Hugging Face Integration:** Seamless inference via Hugging Face endpoints.
- 🔗 **LangChain Pipeline:** Robust LLM integration using LangChain Core and Community components.
- 🎛️ **Customizable Generation Parameters:** Adjustable temperature and token limits.
- 🔐 **Secure Token Handling:** Support for environment variables, sidebar inputs, and Streamlit Secrets.
- 🧠 **Session Memory:** Preserves multi-turn conversation history during active sessions.
- 🗑️ **Reset Chat:** One-click clear button to reset conversation state.
- 🌙 **Dark-Themed UI:** Sleek and eye-friendly dark mode.
- 📱 **Responsive Design:** Optimized for both desktop and mobile web viewports.

---

## 🛠️ Tech Stack

| Technology | Purpose |
| :--- | :--- |
| **Python** | Core programming language |
| **Streamlit** | Web application framework and UI |
| **LangChain Core** | Base abstractions for messages and chains |
| **LangChain Hugging Face** | Integration bridge for Hugging Face endpoints |
| **Hugging Face Hub** | LLM inference platform |
| **python-dotenv** | Local environment variable management |

---

## 🧠 Model

- **Current Default:** `openai/gpt-oss-120b`
- **Integration Class:** `HuggingFaceEndpoint` wrapped with `ChatHuggingFace`
- **Dynamic Controls:**
  - **Temperature:** `0.01` – `1.0` *(Default: `0.7`)*
  - **Max Output Tokens:** `64` – `1024` *(Default: `256`)*

---

## 📂 Project Structure

```text
MindForge/
│
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── .gitignore              # Files to ignore in Git
├── .env.example            # Example template for environment variables
│
└── .streamlit/
    └── config.toml         # Streamlit UI theme and server settings
