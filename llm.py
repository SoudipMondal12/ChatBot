"""Model settings and API calls. Each provider's key is used only for its own models."""
import re
import tomllib
from pathlib import Path

import streamlit as st
from openai import OpenAI

HISTORY_LIMIT = 12  # past messages sent to the model

with open(Path(__file__).parent / "models.toml", "rb") as f:
    CONFIG = tomllib.load(f)
PROVIDERS = CONFIG["providers"]


CODE = re.compile(r"(```[\s\S]*?(?:```|$)|`[^`\n]*`)")
BLOCK_MATH = re.compile(r"(?<!\\)\\\[(.+?)(?<!\\)\\\]", re.S)
INLINE_MATH = re.compile(r"(?<!\\)\\\((.+?)(?<!\\)\\\)", re.S)


def fix_math(text):
    r"""Rewrite \[..\] and \(..\) as $$..$$ and $..$, which Streamlit can render."""
    parts = CODE.split(text)
    for i in range(0, len(parts), 2):  # odd items are code, so leave them alone
        part = BLOCK_MATH.sub(
            lambda m: "\n\n$$\n" + " ".join(m[1].split()) + "\n$$\n\n", parts[i])
        parts[i] = INLINE_MATH.sub(lambda m: f"${m[1].strip()}$", part)
    return "".join(parts)


def secret(name, default=None):
    try:
        return st.secrets.get(name, default)
    except FileNotFoundError:
        return default


def available_models():
    """Models whose provider has a key, labelled for the dropdown."""
    return {
        f"{PROVIDERS[m['provider']]['label']}: {m['name']}": m
        for m in CONFIG["models"]
        if secret(PROVIDERS[m["provider"]]["key_name"])
    }


def get_client(model):
    provider = PROVIDERS[model["provider"]]
    return OpenAI(api_key=secret(provider["key_name"]), base_url=provider["base_url"],
                  timeout=120, max_retries=1)


def with_images(text, images):
    parts = [{"type": "text", "text": text}]
    parts += [{"type": "image_url", "image_url": {"url": u}} for u in images]
    return parts


def describe_images(images):
    """For text-only models: ask a vision model what is in the images."""
    readers = [m for m in available_models().values() if m["vision"]]
    if not readers:
        raise RuntimeError("No image-reading model is set up. Add a Gemini or Groq key.")
    readers.sort(key=lambda m: m["id"] != CONFIG["vision_helper"])  # preferred first
    helper = readers[0]
    reply = get_client(helper).chat.completions.create(
        model=helper["id"],
        messages=[{"role": "user", "content": with_images(
            "Describe these images in detail and copy out any text in them.", images)}],
        max_tokens=2048,
        extra_body=helper.get("extra"),
    )
    return reply.choices[0].message.content or ""


def build_messages(history, model, system_prompt):
    limit = PROVIDERS[model["provider"]]["max_file_chars"]
    recent = history[-HISTORY_LIMIT:]
    last_img = max((i for i, m in enumerate(recent) if m.get("images")), default=None)
    out = [{"role": "system", "content": system_prompt}]
    for i, m in enumerate(recent):
        files = m.get("file_text", "")
        if len(files) > limit:
            files = files[:limit] + "\n[File cut off here: too long for this model]"
        content = m["text"] + files
        if m.get("images"):
            if model["vision"] and i == last_img:  # send only the latest images
                content = with_images(content or "Look at these images.", m["images"])
            elif not model["vision"]:
                if "description" not in m:
                    m["description"] = describe_images(m["images"])
                content += f"\n\n[Description of attached images]\n{m['description']}"
        out.append({"role": m["role"], "content": content})
    return out


def stream_reply(model, messages, temperature, max_tokens):
    stream = get_client(model).chat.completions.create(
        model=model["id"], messages=messages, temperature=temperature,
        max_tokens=max_tokens, stream=True, extra_body=model.get("extra"),
    )
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


def friendly_error(err, model):
    print(f"Model error: {err!r}")  # full detail goes to the terminal or app logs
    if isinstance(err, RuntimeError):
        return str(err)
    provider = PROVIDERS[model["provider"]]
    who, key = provider["label"], provider["key_name"]
    return {
        401: f"{who} rejected the key. Check {key} in secrets.",
        402: f"The {who} account has no credits left. Pick a Google or Groq model.",
        403: f"{key} does not have permission for this model.",
        404: f"{who} does not offer this model to your key. Pick another one.",
        413: "That was too large for this model. Send less text or a smaller file.",
        429: f"{who}'s usage limit is reached. Wait a minute or pick another model.",
    }.get(getattr(err, "status_code", None),
          f"{who} could not answer. Try again or pick another model.")