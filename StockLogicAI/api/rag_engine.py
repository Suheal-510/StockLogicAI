import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

# Configuration
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "data/faiss_index")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

class DummyLLM:
    """A fallback LLM when no OpenAI key is provided, just for testing."""
    def invoke(self, input_data):
        class DummyResponse:
            def __init__(self, text):
                self.content = text
        return DummyResponse("This is a simulated response because OPENAI_API_KEY is not set. In a real scenario, the LLM would synthesize this answer based on the retrieved context.")

def get_embeddings():
    """Returns the embedding model based on available keys."""
    if OPENAI_API_KEY:
        print("Using OpenAI Embeddings")
        return OpenAIEmbeddings(model="text-embedding-3-small")
    else:
        print("Using local HuggingFace Embeddings (SentenceTransformers)")
        return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def get_llm():
    """Returns the LLM based on available keys."""
    if OPENAI_API_KEY:
        print("Using OpenAI GPT-4o-mini")
        return ChatOpenAI(model="gpt-4o-mini", temperature=0)
    else:
        print("Using Dummy LLM for testing")
        return DummyLLM()

def get_vector_store():
    """Loads the FAISS index if it exists, otherwise creates a new empty one."""
    embeddings = get_embeddings()
    if os.path.exists(VECTOR_DB_PATH):
        try:
            vector_store = FAISS.load_local(VECTOR_DB_PATH, embeddings, allow_dangerous_deserialization=True)
            return vector_store
        except Exception as e:
            print(f"Error loading FAISS index: {e}")
            return None
    return None

def add_documents_to_index(chunks: List[Document]):
    """Adds new document chunks to the FAISS index and saves it."""
    embeddings = get_embeddings()
    vector_store = get_vector_store()
    
    if vector_store:
        vector_store.add_documents(chunks)
    else:
        # Create new index
        vector_store = FAISS.from_documents(chunks, embeddings)
        
    os.makedirs(os.path.dirname(VECTOR_DB_PATH), exist_ok=True)
    vector_store.save_local(VECTOR_DB_PATH)
    return True

def query_rag(query: str) -> Dict[str, Any]:
    """Queries the RAG system and returns the answer and source documents."""
    vector_store = get_vector_store()
    if not vector_store:
        return {
            "answer": "The knowledge base is currently empty. Please upload some inventory manuals first.",
            "sources": []
        }
        
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})
    llm = get_llm()
    
    if isinstance(llm, DummyLLM):
        # Handle dummy LLM execution manually since it doesn't support the LCEL chains directly
        docs = retriever.invoke(query)
        answer = llm.invoke(None).content
        return {
            "answer": answer,
            "sources": docs
        }

    # System prompt for retail inventory assistant
    system_prompt = (
        "You are StockLogic AI, an intelligent assistant for Retail Operations managers. "
        "Your goal is to answer questions regarding inventory rules, safety stock, and reorder procedures. "
        "Use the following pieces of retrieved context to answer the question. "
        "If you don't know the answer based on the context, say that you don't know. "
        "Keep the answer concise, professional, and grounded in the provided context.\n\n"
        "Context:\n{context}"
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])

    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)
    
    response = rag_chain.invoke({"input": query})
    
    return {
        "answer": response["answer"],
        "sources": response["context"]
    }
