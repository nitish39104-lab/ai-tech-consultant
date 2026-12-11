import httpx
import streamlit as st

API = "http://127.0.0.1:8000"
st.title("Knowledge Brain")
ask_tab, expert_tab = st.tabs(["Ask", "Expert desk"])

with ask_tab:
    with st.form("ask"):
        question = st.text_input("Your question")
        asked = st.form_submit_button("Ask")
    if asked and len(question.strip()) >= 3:
        try:
            with st.spinner("Searching the help center. This can take a minute."):
                response = httpx.post(f"{API}/query", json={"question": question}, timeout=320)
                response.raise_for_status()
            reply = response.json()
            if reply["answered"]:
                st.markdown(reply["answer"])
                st.subheader("Sources")
                for url in reply["sources"]:
                    st.markdown(f"- {url}")
                st.caption("AI answer. Check the source before acting.")
            else:
                st.warning("I do not know this. I created a task for a human expert.")
        except httpx.HTTPError:
            st.error("Knowledge service unavailable. Please try again.")

with expert_tab:
    try:
        waiting = httpx.get(f"{API}/escalations", timeout=10).json()
        if not waiting:
            st.success("No open questions.")
        else:
            with st.form("resolve", clear_on_submit=True):
                chosen = st.selectbox("Open question", waiting)
                answer = st.text_area("Approved answer")
                expert = st.text_input("Your name")
                if st.form_submit_button("Approve and add to memory"):
                    result = httpx.post(f"{API}/escalations/resolve", timeout=30, json={
                        "question": chosen, "answer": answer, "expert": expert})
                    if result.is_success:
                        st.success("Saved. The answer is now searchable.")
                    else:
                        st.error("Not saved. Fill in both the answer and your name.")
    except httpx.HTTPError:
        st.error("Knowledge service unavailable.")
