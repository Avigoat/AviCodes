n
        {"role": "assistant", "content": "Hi! Ask me anything or toggle on an API key in the sidebar."}
    ]

# Render past messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


def generate_reply(history: list[dict], persona_name: str, enable_llm: bool, key: str) -> str:
    if enable_llm:
        if not key:
            return "Please enter an OpenAI API key in the sidebar (or disable **Use OpenAI API** for demo mode)."
        try:
            from openai import OpenAI

            client = OpenAI(api_key=key)
            payload = [{"role": "system", "content": SYSTEM_PROMPTS[persona_name]}] + history
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=payload,
            )
            return resp.choices[0].message.content or ""
        except Exception as exc:
            return f"API error: {exc}"

    # Fallback demo logic when running without an API key
    last_user_msg = history[-1]["content"] if history else ""
    return (
        f"**[{persona_name} — Demo Mode]** You said: *\"{last_user_msg}\"*\n\n"
        "Turn on **Use OpenAI API** and add a key in the sidebar (or swap this function for your own model/rules) to power real AI replies."
    )


# Handle new user input
if prompt := st.chat_input("Type your message..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply = generate_reply(
                st.session_state.messages,
                persona_name=persona,
                enable_llm=use_openai,
                key=api_key,
            )
        st.markdown(reply)

    st.session_state.mend({"role": "assistant", "content": re