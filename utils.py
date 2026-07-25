import streamlit as st
from google import genai
from tavily import TavilyClient


def get_gemini_client() -> genai.Client:
    return genai.Client(api_key=st.secrets["GEMINI_API_KEY"])


def get_tavily_client() -> TavilyClient:
    return TavilyClient(api_key=st.secrets["TAVILY_API_KEY"])
