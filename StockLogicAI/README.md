# 📦 StockLogic AI
**Inventory Rule Intelligence Assistant**

StockLogic AI is a production-ready Retrieval-Augmented Generation (RAG) system designed to help retail managers query complex inventory documentation (SOPs, restocking manuals).

## Features
- **FastAPI Backend**: Robust API for document upload and querying.
- **Streamlit Frontend**: Interactive Chatbot UI and Admin Dashboard.
- **FAISS Vector DB**: Local, fast similarity search.
- **LangChain Orchestration**: Connects document chunks with embeddings and LLMs.
- **Query Analytics**: Tracks user queries and confidence scores in SQLite.

## Setup Instructions

### 1. Install Dependencies
Make sure you have Python 3.9+ installed.
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Set Environment Variables
The `.env` file contains settings. 
By default, the system will run completely locally without an API key (using HuggingFace `SentenceTransformers` for embeddings and a dummy fallback LLM for generation). 

**For Production / Real Answers**:
Add your OpenAI API key to the `.env` file to use `text-embedding-3-small` and `gpt-4o-mini`.
```env
OPENAI_API_KEY=sk-your-key-here
```

### 3. Generate Sample Data (Optional)
Run the script to generate a sample Inventory Policy PDF to test the system:
```bash
python generate_sample.py
```

### 4. Run the Application

You need to run both the FastAPI backend and the Streamlit frontend.

**Terminal 1 (Backend):**
```bash
uvicorn api.main:app --reload --port 8000
```

**Terminal 2 (Frontend):**
```bash
streamlit run ui/app.py
```

## Usage
1. Go to the Admin Dashboard (usually `http://localhost:8501/admin` or via the sidebar).
2. Upload the `data/docs/sample_inventory_policy.pdf` (or any other PDF).
3. Go back to the Chat tab and ask:
   - *"What is the reorder point formula?"*
   - *"How do we calculate safety stock for seasonal demand?"*
4. View the expandable source references showing exactly where the answer came from.
