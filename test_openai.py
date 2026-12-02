
import os
import streamlit as st

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    st.error("OpenAI API key not found!")
    st.stop()

# Connect to OpenAI
llm = ChatOpenAI(
    model="gpt-6-luna",
    api_key=api_key
)

# Test AI response
st.title("OpenAI API Connection Test")

if st.button("Test AI Connection"):

    try:
        response = llm.invoke(
            "Hello! Introduce yourself in one sentence."
        )

        st.success("OpenAI API connected successfully!")

        st.write("AI Response:")
        st.write(response.content)

    except Exception as e:
        st.error(f"API Error: {e}")
