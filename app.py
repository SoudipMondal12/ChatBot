import hmac
import html
from pathlib import Path

import streamlit as st

from files import ALL_TYPES, IMAGE_TYPES, extract_text, image_to_data_url
from llm import (PROVIDERS, available_models, build_messages, fix_math,
                 friendly_error, secret, stream_reply)

st.set_page_config(page_title="MindForge", page_icon="⚒️", layout="centered")
CSS = (Path(__file__).parent / "style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

WORDMARK = "<div class='wordmark'>MindForge</div>"
STARTERS = [
    "Explain the bias–variance tradeoff with a small example",
    "Quiz me on probability, one question at a time",
    "Help me plan an exploratory analysis of a new dataset",
]

# ---------- Optional password (protects your free limits) ----------
password = secret("APP_PASSWORD")
if password and not st.session_state.get("unlocked"):
    st.markdown(WORDMARK, unsafe_allow_html=True)
    entered = st.text_input("Password", type="password")
    if entered:
        if hmac.compare_digest(entered.encode(), str(password).encode()):
            st.session_state.unlocked = True
            st.rerun()
        st.error("That password is not correct.")
    st.stop()

models = available_models()
if not models:
    st.markdown(WORDMARK, unsafe_allow_html=True)
    st.info("Add GEMINI_API_KEY or GROQ_API_KEY to .streamlit/secrets.toml, then restart.")
    st.stop()

st.session_state.setdefault("messages", [])
st.session_state.setdefault("sent", 0)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(WORDMARK, unsafe_allow_html=True)
    model = models[st.selectbox("Model", list(models))]
    provider = PROVIDERS[model["provider"]]
    st.caption("Reads images itself." if model["vision"]
               else "Text only. Another model describes your images to it.")
    with st.expander("Reply settings"):
        temperature = st.slider("Creativity", 0.0, 1.0, 0.7, 0.05)
        max_tokens = st.slider("Longest reply (tokens)", 256, 8192,
                               provider["max_reply"], 256,
                               key=f"len_{model['provider']}")
        system_prompt = st.text_area("Instructions for the model",
                                     "You are a helpful assistant.")
    if st.button("New chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.markdown("<div class='credit'>Created by Soudip Mondal</div>", unsafe_allow_html=True)

# The accent colour shows which company is answering
st.markdown(f"<style>:root {{ --accent: {provider['color']}; }}</style>",
            unsafe_allow_html=True)


def label(name, color):
    st.markdown(f"<div class='who' style='--mark:{color}'>{html.escape(name)}</div>",
                unsafe_allow_html=True)


def show(msg, key):
    with st.container(key=f"{msg['role']}_{key}"):
        if msg["role"] == "assistant":
            label(msg["model"], msg["color"])
        for url in msg.get("images", []):
            st.image(url, width=240)
        for name in msg.get("files", []):
            st.markdown(f"<span class='chip'>{html.escape(name)}</span>",
                        unsafe_allow_html=True)
        if msg["text"]:
            st.markdown(fix_math(msg["text"]))


prompt = st.chat_input("Message MindForge or attach a file",
                       accept_file="multiple", file_type=ALL_TYPES)
starter = st.session_state.pop("starter", None)

# ---------- Conversation ----------
if not st.session_state.messages and not prompt and not starter:
    with st.container(key="welcome"):
        st.markdown(
            "<h1>What are you working on?</h1>"
            "<p>Ask a question, or attach a photo, PDF, spreadsheet or code file.</p>",
            unsafe_allow_html=True,
        )
        for i, text in enumerate(STARTERS):
            st.button(text, key=f"s{i}", use_container_width=True,
                      on_click=st.session_state.__setitem__, args=("starter", text))

for i, msg in enumerate(st.session_state.messages):
    show(msg, i)

if prompt or starter:
    if st.session_state.sent >= int(secret("MAX_MESSAGES", 30)):
        st.warning("This session has reached its message limit.")
        st.stop()

    user = {"role": "user", "text": starter or prompt.text or "", "images": [],
            "files": [], "file_text": ""}
    for up in (prompt.files if prompt else []):
        try:
            if up.name.rsplit(".", 1)[-1].lower() in IMAGE_TYPES:
                user["images"].append(image_to_data_url(up.getvalue()))
            else:
                text = extract_text(up.name, up.getvalue())
                user["file_text"] += f"\n\n--- File: {up.name} ---\n{text}"
                user["files"].append(up.name)
        except Exception:
            st.warning(f"Could not read {up.name}, so it was left out.")

    if user["text"] or user["images"] or user["files"]:
        st.session_state.sent += 1
        count = len(st.session_state.messages)
        show(user, count)
        with st.container(key=f"assistant_{count + 1}"):
            label(model["name"], provider["color"])
            try:
                with st.spinner("Thinking"):
                    messages = build_messages(
                        st.session_state.messages + [user], model, system_prompt)
                slot, answer = st.empty(), ""
                for piece in stream_reply(model, messages, temperature, max_tokens):
                    answer += piece
                    slot.markdown(fix_math(answer))
                if not answer:
                    raise RuntimeError("The reply was empty. Raise 'Longest reply' and retry.")
                st.session_state.messages += [
                    user,
                    {"role": "assistant", "text": answer,
                     "model": model["name"], "color": provider["color"]},
                ]
            except Exception as error:
                st.error(friendly_error(error, model))