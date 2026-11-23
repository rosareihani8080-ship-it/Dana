import os
import requests
import gradio as gr

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/chat")

CSS = """
.gradio-container, .gradio-container * {
    direction: rtl;
    text-align: right;
    font-family: Tahoma, "Segoe UI", sans-serif;
}
textarea, input {
    direction: rtl;
    text-align: right;
}
"""



def to_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    return str(content)


def respond(message, history):
    api_history = [
        {"role": m["role"], "content": to_text(m["content"])}
        for m in history
        if m.get("role") in ("user", "assistant")
    ]
    r = requests.post(
        API_URL,
        json={"question": message, "history": api_history},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["answer"]


demo = gr.ChatInterface(fn=respond, title="Dana")

if __name__ == "__main__":
        demo.launch(css=CSS)