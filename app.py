
import os
import streamlit as st

st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🔬",
    layout="wide"
)

st.title("🔬 AI Research Agent")
st.write("Enter a topic and generate an AI research report.")

# Load Groq API key
try:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except Exception:
    st.error("Groq API key is missing. Add it in Streamlit Secrets.")
    st.stop()

# Research topic
topic = st.text_area(
    "Enter your research topic",
    placeholder="Example: Artificial Intelligence in Cyber Security",
    height=120
)

# Generate report
if st.button("🚀 Generate Research Report", type="primary"):

    if not topic.strip():
        st.warning("Please enter a research topic.")

    else:
        try:
            with st.spinner("AI agent is researching..."):

                from research_agent import generate_research_report

                report = generate_research_report(topic.strip())

            st.session_state["report"] = report
            st.success("Research completed successfully!")

        except Exception as e:
            st.error(f"Error: {str(e)}")

# Display report
if "report" in st.session_state:

    st.divider()
    st.subheader("📄 Research Report")

    st.markdown(st.session_state["report"])

    st.download_button(
        label="⬇️ Download Research Report",
        data=st.session_state["report"],
        file_name="research_report.md",
        mime="text/markdown"
    )
