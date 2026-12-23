import os
import streamlit as st

st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🔬",
    layout="wide",
)

st.title("🔬 AI Research Agent")
st.caption("Research a topic and generate a structured report with CrewAI, Groq and DuckDuckGo.")

# Read the secret before importing the agent module.
try:
    api_key = st.secrets["GROQ_API_KEY"]
    if not api_key or api_key == "your_groq_api_key_here":
        raise ValueError("Please add your real Groq API key.")
    os.environ["GROQ_API_KEY"] = api_key
except Exception:
    st.error("Groq API key is missing. Add GROQ_API_KEY in Streamlit Cloud → App settings → Secrets.")
    st.stop()

topic = st.text_area(
    "Research topic",
    placeholder="Example: Applications of artificial intelligence in cyber security",
    height=110,
)

depth = st.selectbox("Research depth", ["Standard", "Detailed"], index=0)

if st.button("🚀 Generate research report", type="primary", disabled=not topic.strip()):
    try:
        from research_agent import generate_research_report
