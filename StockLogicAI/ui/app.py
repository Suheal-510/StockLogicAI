import streamlit as st
import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="StockLogic AI", page_icon="📦", layout="centered")

st.title("📦 StockLogic AI")
st.subheader("Inventory Rule Intelligence Assistant")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "sources" in message and message["sources"]:
            with st.expander("View Sources"):
                for idx, src in enumerate(message["sources"]):
                    st.markdown(f"**Source {idx+1}:** {src['source']} (Page {src['page']})")
                    st.info(src['content'])

# React to user input
if prompt := st.chat_input("Ask about inventory rules, safety stock, etc..."):
    # Display user message in chat message container
    st.chat_message("user").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.spinner("Thinking..."):
        try:
            # Send to backend
            response = requests.post(f"{API_URL}/query", json={"query": prompt})
            
            if response.status_code == 200:
                data = response.json()
                answer = data["answer"]
                sources = data["sources"]
                confidence = data.get("confidence", "Unknown")
                
                with st.chat_message("assistant"):
                    st.markdown(answer)
                    
                    if sources:
                        st.caption(f"Confidence: {confidence}")
                        with st.expander("View Sources"):
                            for idx, src in enumerate(sources):
                                st.markdown(f"**Source {idx+1}:** {src['source']} (Page {src['page']})")
                                st.info(src['content'])
                    else:
                        st.caption("No sources retrieved.")

                # Add assistant response to chat history
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": answer,
                    "sources": sources
                })
            else:
                st.error(f"Error: {response.text}")
        except requests.exceptions.ConnectionError:
            st.error("Failed to connect to the backend. Is the FastAPI server running?")
