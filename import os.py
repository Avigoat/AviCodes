import os
import streamlit as st

st.set_page_config(page_title="Python Chatbot", page_icon="💬", layout="centered")
st.title("💬 Python Chatbot")
st.caption("Built with Python & Streamlit — ready to publish.")

SYSTEM_PROMPTS = {
    "Helpful Assistant": "You are a clear, friendly, and helpful assistant.",
    "Coding Tutor": "You are a patient coding tutor. Explain concepts clearly with small Python examples.",
    "Concise Editor": "You are a sharp editor. Keep answers brief, structured, and direct.",
}

# Sidebar settings
with st.sidebar:
    st.header("Settings")
    persona = st.selectbox(
        "Bot Persona",
        list(SYSTEM_PROMPTS.keys()),
    )
    use_openai = st.toggle("Use OpenAI API", value=False)
    model_name = st.text_input(
        "Model",
        value="gpt-4o-mini",
        disabled=not use_openai,
        help="Enter any chat model available on your OpenAI account.",
    )
    env_key = os.environ.get("OPENAI_API_KEY", "")
    api_key = st.text_input(
        "OpenAI API Key",
        value=env_key,
        type="password",
        help="Or set OPENAI_API_KEY in your hosting platform's environment variables.",
    )
    if st.button("Clear Chat", width="stretch"):  #
        st.session_state.messages = []
        st.rerun()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi! Ask me anything or toggle on **Use OpenAI API** in the sidebar.",
        }
    ]

# Render past messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


def stream_openai_reply(history: list[dict], persona_name: str, key: str, model: str):
    from openai import OpenAI

    client = OpenAI(api_key=key)
    payload = [{"role": "system", "content": SYSTEM_PROMPTS[persona_name]}] + [
        {"role": m["role"], "content": m["content"]} for m in history
    ]
    stream = client.chat.completions.create(
        model=model.strip() or "gpt-4o-mini",
        messages=payload,
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            yield delta


def demo_reply(history: list[dict], persona_name: str) -> str:
    last_user_msg = history[-1]["content"] if history else ""
    return (
        f"**[{persona_name} — Demo Mode]** You said: *\"{last_user_msg}\"*\n\n"
        "Turn on **Use OpenAI API** and add a key in the sidebar to get real AI responses."
    )


# Handle new user input
if prompt := st.chat_input("Type your message..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if use_openai:
            if not api_key.strip():
                reply = (
                    "Please enter an **OpenAI API Key** in the sidebar "
                    "(or turn off **Use OpenAI API** to stay in Demo Mode)."
                )
                st.warning(reply)
            else:
                try:
                    reply = st.write_stream(
                        stream_openai_reply(
                            st.session_state.messages,
                            persona_name=persona,
                            key=api_key.strip(),
                            model=model_name,
                        )
                    )
                    if not isinstance(reply, str):
                        reply = "".join(reply)
                except Exception as exc:
                    reply = f"API error: {exc}"
                    st.error(reply)
        else:
            reply = demo_reply(st.session_state.messages, persona_name=persona)
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})