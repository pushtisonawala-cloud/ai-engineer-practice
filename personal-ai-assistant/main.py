
import streamlit as st
from pathlib import Path

from resume_parser import extract_resume_text
from chatbot import chat_with_ai

st.set_page_config(
    page_title="Pushti AI Assistant",
    page_icon="🤖"
)

st.title("Pushti's AI Career Assistant")

st.write(
    "Ask me about my skills, projects and experience."
)

resume_path = Path(__file__).resolve().parent / "resume" / "pushti_resume.pdf"

if not resume_path.exists():
    st.error(f"Resume not found at {resume_path}")
else:
    profile_context = extract_resume_text(resume_path)
    st.success("Resume loaded successfully!")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_input = st.chat_input(
        "Ask something about Pushti..."
    )

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):

            response = st.write_stream(
                chat_with_ai(
                    profile_context,
                    st.session_state.messages
                )
            )

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })
