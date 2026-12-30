# MindForge
Multimodal chat (text, images, documents) using Gemini, Groq and Hugging Face.

## Run locally (Python 3.11+)
    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Put your keys in `.streamlit/secrets.toml` (see `secrets.toml.example`).
- Gemini key: https://aistudio.google.com/apikey
- Groq key: https://console.groq.com/keys

## Deploy on Streamlit Community Cloud
1. Push to GitHub. `.gitignore` keeps `secrets.toml` out.
2. share.streamlit.io -> Create app -> main file `app.py`.
3. Advanced settings -> Secrets: paste your secrets.toml contents.

## Add a model
Add a `[[models]]` block in `models.toml`.
