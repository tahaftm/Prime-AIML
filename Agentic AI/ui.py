import streamlit as st
from youtube_vdo_analyzer import get_yt_Agent

st.set_page_config(
    page_title="Youtube Video Analyzer",
    layout="centered"
)

st.title("🎥 AI Youtube Video Analyzer")

@st.cache_resource
def get_agent():
    return get_yt_Agent()

agent = get_agent()

video_link = st.text_input("Enter Youtube Video Link:")

button = st.button("Analyze Video")

if video_link and button:
    with st.spinner("Analyzing video..."):
        response = agent.run(f"Analyze this video: {video_link}")

    st.markdown("Analysis report of video: ")
    st.markdown(response.content)