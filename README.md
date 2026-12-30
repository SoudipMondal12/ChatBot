# MindForge

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.45%2B-FF4B4B?logo=streamlit&logoColor=white)

A multimodal chat app. Ask questions, attach images or documents, and switch between Gemini, Groq and Hugging Face models.

**Jump to:** [Features](#features) | [Quick start](#quick-start) | [Models](#models) | [How it works](#how-it-works) | [Deploy](#deploy) | [Customise](#customise) | [Troubleshooting](#troubleshooting)

## Features

- Chat with images, PDF, Word, Excel, CSV, text and code files
- Images work with text-only models too
- Replies stream as they are written, with LaTeX maths rendered
- API keys stay in Streamlit secrets, so visitors never enter one
- Optional password and per-session message limit

## Quick start

You need Python 3.11 or newer and at least one API key.

**1. Get the code**

```bash
git clone <your-repo-url>
cd mindforge
python -m pip install -r requirements.txt
```

**2. Add your keys** in `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your_gemini_key"
GROQ_API_KEY = "your_groq_key"
# HF_TOKEN = "hf_your_token"
# APP_PASSWORD = "choose-a-password"
MAX_MESSAGES = 30
```

<details>
<summary><b>Where do I get the keys?</b></summary>

| Key | Where | Notes |
|---|---|---|
| `GEMINI_API_KEY` | [Google AI Studio](https://aistudio.google.com/apikey) | Has a free tier |
| `GROQ_API_KEY` | [Groq Console](https://console.groq.com/keys) | Has a free plan |
| `HF_TOKEN` | [Hugging Face tokens](https://huggingface.co/settings/tokens) | Needs "Make calls to Inference Providers" and paid credits |

</details>

**3. Run**

```bash
python -m streamlit run app.py
```

Open http://localhost:8501.

## Models

A model appears only if its provider's key is set.

<details>
<summary><b>Google Gemini</b></summary>

| Model | Reads images |
|---|---|
| Gemini 3.8 Flash | Yes |
| Gemini 3.5 Flash-Lite | Yes |

</details>

<details>
<summary><b>Groq</b></summary>

| Model | Reads images |
|---|---|
| Qwen 3.8 27B | Yes |
| GPT-OSS 120B | Through a helper model |
| GPT-OSS 20B | Through a helper model |

</details>

<details>
<summary><b>Hugging Face (paid credits)</b></summary>

| Model | Reads images |
|---|---|
| Qwen4 35B | Yes |
| Gemma 4 31B | Yes |
| Llama 3.3 70B | Through a helper model |
| DeepSeek V4.1 Flash | Yes |

</details>

Free limits change often, so check them in each provider's console.

## How it works

```mermaid
flowchart LR
    U[Your message] --> F{Attachment?}
    F -- Document --> T[Extract text]
    F -- Image --> V{Model reads images?}
    F -- None --> M[Chosen model]
    T --> M
    V -- Yes --> M
    V -- No --> H[Helper describes image]
    H --> M
    M --> R[Streamed reply]
```

| File | Purpose |
|---|---|
| `app.py` | Interface and chat flow |
| `llm.py` | API calls, message building, maths formatting |
| `files.py` | Reads uploaded files |
| `models.toml` | Providers and models |
| `style.css` | Design |
| `.streamlit/config.toml` | Theme and upload limit |

## Deploy

On Streamlit Community Cloud:

- [ ] Push the project to GitHub
- [ ] Check that `.streamlit/secrets.toml` is **not** in the repository
- [ ] On [share.streamlit.io](https://share.streamlit.io), create an app with `app.py` as the main file
- [ ] Paste your secrets under **Advanced settings > Secrets**
- [ ] Set `APP_PASSWORD` if you don't want strangers using your limits
- [ ] Deploy, then test one model from each provider

## Customise

<details>
<summary><b>Add a model</b></summary>

Add a block to `models.toml`:

```toml
[[models]]
name = "Display name"
id = "model-id-from-the-provider"
provider = "groq"    # google, groq or huggingface
vision = false       # true if it reads images
```

</details>

<details>
<summary><b>Add a provider</b></summary>

Any OpenAI-compatible API works. Add it to `models.toml`, then put its key in secrets.

```toml
[providers.myprovider]
label = "My Provider"
key_name = "MYPROVIDER_API_KEY"
base_url = "https://api.example.com/v1"
color = "#2f6f5e"
max_reply = 2048
max_file_chars = 30000
```

</details>

<details>
<summary><b>Change the look</b></summary>

Edit `style.css` for layout and fonts, and `.streamlit/config.toml` for theme colours. Each provider's accent colour is in `models.toml`.

</details>


## Privacy

Messages and attachments are sent to the provider of the model you pick, and images may also go to the helper model's provider. Don't upload confidential material.

---

Created by **Soudip Mondal**
