import streamlit as st

from agent import run_agent

st.title("Filing Analyst Agent")
st.write("Ask a question about Apple's 2026 10-K.")

with st.form("question_form"):
    question = st.text_input("Question")
    submitted = st.form_submit_button("Ask")

if submitted and question.strip():
    with st.spinner("Searching the filing..."):
        answer, steps = run_agent(question)

    # escape $ so Streamlit doesn't treat dollar amounts as math
    st.markdown(answer.replace("$", "\\$"))

    for step in steps:
        with st.expander(step["tool"]):
            st.write(step["input"])
            st.text(step["result"])