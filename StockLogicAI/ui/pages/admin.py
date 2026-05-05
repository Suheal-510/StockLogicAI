import streamlit as st
import requests
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="StockLogic Admin", page_icon="⚙️", layout="wide")

st.title("⚙️ StockLogic AI Admin Dashboard")

tab1, tab2 = st.tabs(["📄 Document Management", "📊 Query Analytics"])

with tab1:
    st.header("Upload Inventory Manuals")
    st.write("Upload PDF documents to update the knowledge base.")
    
    uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")
    
    if st.button("Upload & Index"):
        if uploaded_file is not None:
            with st.spinner("Uploading and processing... This may take a moment."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                    response = requests.post(f"{API_URL}/upload", files=files)
                    
                    if response.status_code == 200:
                        st.success(response.json()["message"])
                    else:
                        st.error(f"Error: {response.text}")
                except requests.exceptions.ConnectionError:
                    st.error("Failed to connect to the backend. Is the FastAPI server running?")
        else:
            st.warning("Please select a file first.")

with tab2:
    st.header("Query Analytics")
    
    if st.button("Refresh Analytics"):
        try:
            response = requests.get(f"{API_URL}/analytics")
            if response.status_code == 200:
                data = response.json()
                st.metric("Total Queries", data["total_queries"])
                
                recent = data["recent_queries"]
                if recent:
                    df = pd.DataFrame(recent)
                    st.subheader("Recent Queries")
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No queries found yet.")
            else:
                st.error("Failed to fetch analytics.")
        except requests.exceptions.ConnectionError:
            st.error("Failed to connect to the backend.")
