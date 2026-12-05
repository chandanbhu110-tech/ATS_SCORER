import streamlit as st
import requests

from frontend.services import api_client


def render():

    st.title("🤖 AI Resume Assistant")

    st.markdown(
        "Ask questions about your resume, ATS score, "
        "missing skills and career improvements."
    )

    # Authentication check
    access_token = st.session_state.get("access_token")

    if not access_token:
        st.warning("Please sign in to use the AI Resume Assistant.")
        return

    # Resume availability check
    resume_bytes = st.session_state.get("chat_resume_bytes")
    resume_filename = st.session_state.get("chat_resume_filename")
    analysis = st.session_state.get("scorer_analysis")

    if not resume_bytes or not analysis:
        st.info(
            "First go to ATS Scorer, upload your resume "
            "and complete the analysis."
        )

        if st.button("Go to ATS Scorer"):
            st.session_state.current_view = "scorer"
            st.rerun()

        return

    # Initialize conversation
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Resume information
    st.success(f"Resume connected: {resume_filename}")

    score = analysis.get(
        "ATS_score",
        analysis.get("ats_score", 0)
    )

    st.metric("Your ATS Score", f"{score}/100")

    st.markdown("---")

    # Suggested questions
    st.markdown("### 💡 Try asking")

    suggestions = [
        "What are the weaknesses in my resume?",
        "How can I improve my ATS score?",
        "Explain my missing skills.",
        "Rewrite my professional summary.",
        "Generate interview questions from my resume."
    ]

    columns = st.columns(2)

    for index, suggestion in enumerate(suggestions):

        with columns[index % 2]:

            if st.button(
                suggestion,
                key=f"suggestion_{index}",
                use_container_width=True
            ):

                st.session_state["pending_chat"] = suggestion
                st.rerun()

    st.markdown("---")

    # Display previous messages
    for chat in st.session_state.chat_messages:

        with st.chat_message(chat["role"]):
            st.markdown(chat["content"])

    # Chat input
    prompt = st.chat_input("Ask anything about your resume...")

    # Handle suggested questions
    if not prompt:
        prompt = st.session_state.pop("pending_chat", None)

    if prompt:

        # Display user message
        st.session_state.chat_messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        # Previous messages, excluding current message
        history = st.session_state.chat_messages[:-1]

        with st.chat_message("assistant"):

            with st.spinner("Analyzing your resume..."):

                try:

                    result = api_client.chat_with_resume(
                        resume_bytes=resume_bytes,
                        filename=resume_filename,
                        message=prompt,
                        history=history,
                        analysis=analysis,
                        access_token=access_token
                    )

                    answer = result["answer"]

                    st.markdown(answer)

                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except requests.RequestException as exc:

                    st.error(f"Chatbot request failed: {exc}")

                except Exception as exc:

                    st.error(f"Unexpected error: {exc}")

    # Clear conversation
    if st.session_state.chat_messages:

        if st.button("🗑️ Clear Conversation"):

            st.session_state.chat_messages = []
            st.rerun()