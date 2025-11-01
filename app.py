# # app.py
# import os
# import streamlit as st
# from sentence_transformers import SentenceTransformer
# from qdrant_client import QdrantClient
# from typing import List

# # Optional Groq integration (only used if GROQ_API_KEY is provided)
# try:
#     from groq import Groq
#     _has_groq = True
# except Exception:
#     _has_groq = False

# # Config
# QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", None)
# COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "documents")
# EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
# GROQ_API_KEY = os.getenv("GROQ_API_KEY", None)

# # UI
# st.set_page_config(page_title="RAG Demo (Qdrant + Groq)", layout="wide")
# st.title("RAG Demo — Qdrant + Groq (optional)")

# st.sidebar.markdown("### Settings")
# qdrant_url = st.sidebar.text_input("Qdrant URL", QDRANT_URL)
# qdrant_api_key = st.sidebar.text_input("Qdrant API Key (optional)", QDRANT_API_KEY)
# collection = st.sidebar.text_input("Collection name", COLLECTION_NAME)
# model_name = st.sidebar.text_input("Embed model", EMBED_MODEL)
# top_k = st.sidebar.slider("Top k results", 1, 20, 5)

# # load resources with caching
# @st.cache_resource
# def load_model(name: str):
#     return SentenceTransformer(name)

# @st.cache_resource
# def load_qdrant(url: str, api_key: str):
#     if api_key:
#         return QdrantClient(url=url, api_key=api_key)
#     return QdrantClient(url=url)

# model = load_model(model_name)
# client = load_qdrant(qdrant_url, qdrant_api_key)

# groq_client = None
# if GROQ_API_KEY and _has_groq:
#     groq_client = Groq(api_key=GROQ_API_KEY)

# def retrieve_docs(query: str, k: int = 5) -> List[dict]:
#     vec = model.encode(query).tolist()
#     results = client.search(collection_name=collection, query_vector=vec, limit=k)
#     # Each result has .payload and .score
#     docs = []
#     for r in results:
#         docs.append({"content": r.payload.get("content"), "file": r.payload.get("file"), "score": getattr(r, "score", None)})
#     return docs

# def ask_groq(query: str, context: str):
#     if not groq_client:
#         return "Groq client not configured or 'groq' package not installed."
#     prompt = f"""You are a helpful assistant. Use the following context to answer the question.

# Context:
# {context}

# Question:
# {query}

# Answer concisely."""
#     resp = groq_client.chat.completions.create(
#         model="llama-3.1-70b-versatile",
#         messages=[{"role": "user", "content": prompt}],
#     )
#     return resp.choices[0].message["content"]

# # Main UI
# query = st.text_input("Enter your question here:")

# if st.button("Search / Ask") or (query and st.session_state.get("auto_run", False)):
#     if not query.strip():
#         st.warning("Please enter a question.")
#     else:
#         with st.spinner("Retrieving relevant chunks..."):
#             docs = retrieve_docs(query, k=top_k)
#         st.subheader("Retrieved chunks")
#         for i, d in enumerate(docs, 1):
#             st.markdown(f"**{i}. file:** `{d['file']}`  \n**score:** {d['score']}\n\n{d['content'][:1000]}")  # show truncated

#         # Optionally call Groq (if configured)
#         if GROQ_API_KEY and _has_groq:
#             with st.spinner("Generating answer from Groq LLM..."):
#                 context = "\n\n".join([d["content"] for d in docs])
#                 answer = ask_groq(query, context)
#             st.subheader("Groq Answer")
#             st.write(answer)
#         else:
#             st.info("Groq not configured or not installed. Only showing retrieved context.")





# import os
# import streamlit as st
# from sentence_transformers import SentenceTransformer
# from qdrant_client import QdrantClient
# from typing import List
# from langchain_groq import ChatGroq
# from dotenv import load_dotenv

# # Load environment variables from .env
# load_dotenv()

# # Config
# QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", None)
# COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "documents")
# EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
# GROQ_API_KEY = os.getenv("GROQ_API_KEY", None)

# # UI
# st.set_page_config(page_title="RAG Demo (Qdrant + Groq)", layout="wide")
# st.title("RAG Demo — Qdrant + Groq (optional)")

# st.sidebar.markdown("### Settings")
# qdrant_url = st.sidebar.text_input("Qdrant URL", QDRANT_URL)
# qdrant_api_key = st.sidebar.text_input("Qdrant API Key (optional)", QDRANT_API_KEY)
# collection = st.sidebar.text_input("Collection name", COLLECTION_NAME)
# model_name = st.sidebar.text_input("Embed model", EMBED_MODEL)
# top_k = st.sidebar.slider("Top k results", 1, 20, 5)

# # Temporary debug: Check if key loaded (remove after testing)
# st.sidebar.write(f"Debug: GROQ_API_KEY loaded? {'Yes' if GROQ_API_KEY else 'No'}")

# # load resources with caching
# @st.cache_resource
# def load_model(name: str):
#     return SentenceTransformer(name)

# @st.cache_resource
# def load_qdrant(url: str, api_key: str):
#     if api_key:
#         return QdrantClient(url=url, api_key=api_key)
#     return QdrantClient(url=url)

# model = load_model(model_name)
# client = load_qdrant(qdrant_url, qdrant_api_key)

# groq_client = ChatGroq(api_key=GROQ_API_KEY, model_name="llama-3.3-70b-versatile") if GROQ_API_KEY else None

# def retrieve_docs(query: str, k: int = 5) -> List[dict]:
#     vec = model.encode(query).tolist()
#     results = client.search(collection_name=collection, query_vector=vec, limit=k)
#     # Each result has .payload and .score
#     docs = []
#     for r in results:
#         docs.append({"content": r.payload.get("content"), "file": r.payload.get("file"), "score": getattr(r, "score", None)})
#     return docs

# def ask_groq(query: str, context: str):
#     if not groq_client:
#         return "Groq client not configured."
#     from langchain_core.messages import HumanMessage, SystemMessage
#     messages = [
#         SystemMessage(content="You are a helpful assistant. Answer the question ONLY using information from the provided context below. Do not add any external knowledge or assumptions. Include all relevant details from the context comprehensively."),
#         SystemMessage(content=f"Context:\n{context}"),
#         HumanMessage(content=f"Question:\n{query}")
#     ]
#     response = groq_client.invoke(messages)
#     return response.content

# # Main UI
# query = st.text_input("Enter your question here:")

# if st.button("Search / Ask") or (query and st.session_state.get("auto_run", False)):
#     if not query.strip():
#         st.warning("Please enter a question.")
#     else:
#         with st.spinner("Retrieving relevant chunks..."):
#             docs = retrieve_docs(query, k=top_k)
#         st.subheader("Retrieved chunks")
#         for i, d in enumerate(docs, 1):
#             st.markdown(f"**{i}. file:** `{d['file']}`  \n**score:** {d['score']}\n\n{d['content'][:1000]}")  # show truncated

#         # Optionally call Groq (if configured)
#         if GROQ_API_KEY:
#             with st.spinner("Generating answer from Groq LLM..."):
#                 context = "\n\n".join([d["content"] for d in docs])
#                 answer = ask_groq(query, context)
#             st.subheader("Groq Answer")
#             st.write(answer)
#         else:
#             st.info("Groq not configured. Only showing retrieved context.")




# import os
# import streamlit as st
# from sentence_transformers import SentenceTransformer
# from qdrant_client import QdrantClient
# from typing import List
# from langchain_groq import ChatGroq
# from dotenv import load_dotenv

# # Load environment variables from .env
# load_dotenv()

# # Config
# QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", None)
# COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "documents")
# EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
# GROQ_API_KEY = os.getenv("GROQ_API_KEY", None)

# # UI
# st.set_page_config(page_title="RAG Demo (Qdrant + Groq)", layout="wide")
# st.title("RAG Demo — Qdrant + Groq (optional)")

# st.sidebar.markdown("### Settings")
# qdrant_url = st.sidebar.text_input("Qdrant URL", QDRANT_URL)
# qdrant_api_key = st.sidebar.text_input("Qdrant API Key (optional)", QDRANT_API_KEY)
# collection = st.sidebar.text_input("Collection name", COLLECTION_NAME)
# model_name = st.sidebar.text_input("Embed model", EMBED_MODEL)
# top_k = st.sidebar.slider("Top k results", 1, 20, 5)

# # Temporary debug: Check if key loaded (remove after testing)
# st.sidebar.write(f"Debug: GROQ_API_KEY loaded? {'Yes' if GROQ_API_KEY else 'No'}")

# # load resources with caching
# @st.cache_resource
# def load_model(name: str):
#     return SentenceTransformer(name)

# @st.cache_resource
# def load_qdrant(url: str, api_key: str):
#     if api_key:
#         return QdrantClient(url=url, api_key=api_key)
#     return QdrantClient(url=url)

# model = load_model(model_name)
# client = load_qdrant(qdrant_url, qdrant_api_key)

# groq_client = ChatGroq(api_key=GROQ_API_KEY, model_name="llama-3.3-70b-versatile") if GROQ_API_KEY else None

# def retrieve_docs(query: str, k: int = 5) -> List[dict]:
#     vec = model.encode(query).tolist()
#     results = client.query_points(collection_name=collection, query=vec, limit=k).points
#     # Each result has .payload and .score
#     docs = []
#     for r in results:
#         docs.append({"content": r.payload.get("content"), "file": r.payload.get("file"), "score": getattr(r, "score", None)})
#     return docs

# def ask_groq(query: str, context: str):
#     if not groq_client:
#         return "Groq client not configured."
#     from langchain_core.messages import HumanMessage, SystemMessage
#     messages = [
#         SystemMessage(content="You are a helpful assistant. Answer the question ONLY using information from the provided context below. Do not add any external knowledge or assumptions. Include all relevant details from the context comprehensively."),
#         SystemMessage(content=f"Context:\n{context}"),
#         HumanMessage(content=f"Question:\n{query}")
#     ]
#     response = groq_client.invoke(messages)
#     return response.content

# # Main UI
# query = st.text_input("Enter your question here:")

# if st.button("Search / Ask") or (query and st.session_state.get("auto_run", False)):
#     if not query.strip():
#         st.warning("Please enter a question.")
#     else:
#         with st.spinner("Retrieving relevant chunks..."):
#             docs = retrieve_docs(query, k=top_k)
#         st.subheader("Retrieved chunks")
#         for i, d in enumerate(docs, 1):
#             st.markdown(f"**{i}. file:** `{d['file']}`  \n**score:** {d['score']}\n\n{d['content'][:1000]}")  # show truncated

#         # Optionally call Groq (if configured)
#         if GROQ_API_KEY:
#             with st.spinner("Generating answer from Groq LLM..."):
#                 context = "\n\n".join([d["content"] for d in docs])
#                 answer = ask_groq(query, context)
#             st.subheader("Groq Answer")
#             st.write(answer)
#         else:
#             st.info("Groq not configured. Only showing retrieved context.")










# import os
# from sentence_transformers import SentenceTransformer
# from qdrant_client import QdrantClient
# from typing import List
# from langchain_groq import ChatGroq
# from dotenv import load_dotenv
# from fastapi import FastAPI, Body
# from pydantic import BaseModel

# # Load environment variables from .env
# load_dotenv()

# # Config
# QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", None)
# COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "documents")
# EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
# GROQ_API_KEY = os.getenv("GROQ_API_KEY", None)

# # Load resources
# model = SentenceTransformer(EMBED_MODEL)
# client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY) if QDRANT_API_KEY else QdrantClient(url=QDRANT_URL)

# groq_client = ChatGroq(api_key=GROQ_API_KEY, model_name="llama-3.3-70b-versatile") if GROQ_API_KEY else None

# def retrieve_docs(query: str, k: int = 5) -> List[dict]:
#     vec = model.encode(query).tolist()
#     results = client.query_points(collection_name=COLLECTION_NAME, query=vec, limit=k).points
#     # Each result has .payload and .score
#     docs = []
#     for r in results:
#         docs.append({"content": r.payload.get("content"), "file": r.payload.get("file"), "score": getattr(r, "score", None)})
#     return docs

# def ask_groq(query: str, context: str):
#     if not groq_client:
#         return "Groq client not configured."
#     from langchain_core.messages import HumanMessage, SystemMessage
#     messages = [
#         SystemMessage(content="You are a helpful assistant. Answer the question ONLY using information from the provided context below. Do not add any external knowledge or assumptions. Include all relevant details from the context comprehensively."),
#         SystemMessage(content=f"Context:\n{context}"),
#         HumanMessage(content=f"Question:\n{query}")
#     ]
#     response = groq_client.invoke(messages)
#     return response.content

# app = FastAPI()

# class QueryRequest(BaseModel):
#     query: str
#     top_k: int = 5

# @app.post("/rag")
# def rag_query(request: QueryRequest):
#     if not request.query.strip():
#         return {"error": "Please enter a question."}
    
#     docs = retrieve_docs(request.query, request.top_k)
    
#     retrieved_chunks = []
#     for i, d in enumerate(docs, 1):
#         retrieved_chunks.append({
#             "index": i,
#             "file": d['file'],
#             "score": d['score'],
#             "content": d['content'][:1000]  # truncated as in original
#         })
    
#     answer = ""
#     if GROQ_API_KEY:
#         context = "\n\n".join([d["content"] for d in docs])
#         answer = ask_groq(request.query, context)
#     else:
#         answer = "Groq not configured. Only showing retrieved context."
    
#     return {
#         "retrieved_chunks": retrieved_chunks,
#         "groq_answer": answer
#     }



# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel
# import os
# from sentence_transformers import SentenceTransformer
# from qdrant_client import QdrantClient
# from typing import List
# from langchain_groq import ChatGroq
# from dotenv import load_dotenv

# # Load environment variables
# load_dotenv()

# # Config
# QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", None)
# COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "documents")
# EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
# GROQ_API_KEY = os.getenv("GROQ_API_KEY", None)

# # Load resources
# model = SentenceTransformer(EMBED_MODEL)
# client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY) if QDRANT_API_KEY else QdrantClient(url=QDRANT_URL)
# groq_client = ChatGroq(api_key=GROQ_API_KEY, model_name="llama-3.3-70b-versatile") if GROQ_API_KEY else None

# # FastAPI app
# app = FastAPI()

# # ✅ Add CORS middleware
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # or restrict to ["http://127.0.0.1:5500"]
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# class QueryRequest(BaseModel):
#     query: str
#     top_k: int = 5

# def retrieve_docs(query: str, k: int = 5) -> List[dict]:
#     vec = model.encode(query).tolist()
#     results = client.query_points(collection_name=COLLECTION_NAME, query=vec, limit=k).points
#     docs = []
#     for r in results:
#         docs.append({
#             "content": r.payload.get("content"),
#             "file": r.payload.get("file"),
#             "score": getattr(r, "score", None)
#         })
#     return docs

# def ask_groq(query: str, context: str):
#     if not groq_client:
#         return "Groq client not configured."
#     from langchain_core.messages import HumanMessage, SystemMessage
#     messages = [
#         SystemMessage(content="You are a helpful assistant. Answer ONLY using context."),
#         SystemMessage(content=f"Context:\n{context}"),
#         HumanMessage(content=f"Question:\n{query}")
#     ]
#     response = groq_client.invoke(messages)
#     return response.content

# @app.post("/rag")
# def rag_query(request: QueryRequest):
#     if not request.query.strip():
#         return {"error": "Please enter a question."}
    
#     docs = retrieve_docs(request.query, request.top_k)
#     retrieved_chunks = []
#     for i, d in enumerate(docs, 1):
#         retrieved_chunks.append({
#             "index": i,
#             "file": d['file'],
#             "score": d['score'],
#             "content": d['content'][:1000]
#         })
    
#     answer = ""
#     if GROQ_API_KEY:
#         context = "\n\n".join([d["content"] for d in docs if d["content"]])
#         answer = ask_groq(request.query, context)
#     else:
#         answer = "Groq not configured. Only showing retrieved context."
    
#     return {
#         "retrieved_chunks": retrieved_chunks,
#         "groq_answer": answer
#     }






from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field, validator
import os, datetime
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from typing import List
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from pymongo import MongoClient
import time
from collections import defaultdict

# Load environment variables
load_dotenv()

# Config
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", None)
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "documents")
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", None)
MONGO_URI = os.getenv("MONGODB_URI")
# CORS configuration from environment variables
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000").split(",")

# Rate limiting configuration
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "10"))
RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", "60"))  # in seconds

# Simple in-memory rate limiting (in production, use Redis or similar)
rate_limit_storage = defaultdict(list)

# Load resources
model = SentenceTransformer(EMBED_MODEL)
client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY) if QDRANT_API_KEY else QdrantClient(url=QDRANT_URL)
groq_client = ChatGroq(api_key=GROQ_API_KEY, model_name="llama-3.3-70b-versatile") if GROQ_API_KEY else None

# MongoDB setup with error handling
try:
    mongo_client = MongoClient(MONGO_URI)
    db = mongo_client["LM"]  # explicit database name
    history_collection = db["chat_history"]
except Exception as e:
    print(f"MongoDB connection error: {e}")
    mongo_client = None
    history_collection = None

# FastAPI app
app = FastAPI(title="AI Knowledge Assistant API", description="RAG-based API for document querying and chat history")

# Configure CORS with environment variables
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,  # Configurable via environment variables
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting dependency
def rate_limit(client_ip: str = "127.0.0.1"):
    now = time.time()
    client_requests = rate_limit_storage[client_ip]
    
    # Remove requests outside the time window
    client_requests[:] = [req_time for req_time in client_requests if now - req_time < RATE_LIMIT_WINDOW]
    
    # Check if limit exceeded
    if len(client_requests) >= RATE_LIMIT_REQUESTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Maximum {RATE_LIMIT_REQUESTS} requests per {RATE_LIMIT_WINDOW} seconds."
        )
    
    # Record this request
    client_requests.append(now)
    return True

# Models
class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000, description="Query string for document search")
    top_k: int = Field(5, ge=1, le=20, description="Number of top results to return (1-20)")
    
    @validator('query')
    def validate_query(cls, v):
        if not v or not v.strip():
            raise ValueError('Query cannot be empty')
        return v.strip()

class HistoryItem(BaseModel):
    query: str
    groq_answer: str = ""
    retrieved_chunks: List[dict] = []

# RAG functions
def retrieve_docs(query: str, k: int = 5) -> List[dict]:
    try:
        vec = model.encode(query).tolist()
        results = client.query_points(collection_name=COLLECTION_NAME, query=vec, limit=k).points
        docs = []
        for r in results:
            docs.append({
                "content": r.payload.get("content"),
                "file": r.payload.get("file"),
                "score": getattr(r, "score", None)
            })
        return docs
    except Exception as e:
        print(f"Error retrieving documents: {e}")
        return []

def ask_groq(query: str, context: str):
    if not groq_client:
        return "Groq client not configured."
    try:
        from langchain_core.messages import HumanMessage, SystemMessage
        messages = [
            SystemMessage(content="You are a helpful assistant. Answer ONLY using context."),
            SystemMessage(content=f"Context:\n{context}"),
            HumanMessage(content=f"Question:\n{query}")
        ]
        response = groq_client.invoke(messages)
        return response.content
    except Exception as e:
        print(f"Error with Groq API: {e}")
        return "Error generating response from Groq."

# Input validation is now handled by Pydantic model validation

# Endpoints
@app.post("/rag", description="Submit a query to retrieve relevant document chunks and generate an answer")
async def rag_query(request: QueryRequest):
    # Rate limiting check
    # In a real implementation, you'd get the client IP from the request
    # For now, we'll use a placeholder
    rate_limit("127.0.0.1")
    
    docs = retrieve_docs(request.query, request.top_k)
    retrieved_chunks = []
    for i, d in enumerate(docs, 1):
        retrieved_chunks.append({
            "index": i,
            "file": d['file'],
            "score": d['score'],
            "content": d['content'][:1000]
        })
    
    answer = ""
    if GROQ_API_KEY:
        context = "\n\n".join([d["content"] for d in docs if d["content"]])
        answer = ask_groq(request.query, context)
    else:
        answer = "Groq not configured. Only showing retrieved context."

    # Save to MongoDB history with error handling
    if mongo_client and history_collection:
        try:
            history_collection.insert_one({
                "query": request.query,
                "groq_answer": answer,
                "retrieved_chunks": retrieved_chunks,
                "timestamp": datetime.datetime.utcnow()
            })
        except Exception as e:
            print(f"Error saving to MongoDB: {e}")
            # Log the error for debugging
            import traceback
            traceback.print_exc()
            # Don't fail the request if we can't save to history
    else:
        print("MongoDB not configured or connection failed. Skipping history save.")
    
    return {
        "retrieved_chunks": retrieved_chunks,
        "groq_answer": answer
    }

@app.get("/history", description="Retrieve chat history")
async def get_history():
    if not mongo_client or not history_collection:
        return []
    try:
        chats = list(history_collection.find({}, {"_id":0}).sort("timestamp", 1))  # chronological
        return chats
    except Exception as e:
        print(f"Error retrieving history from MongoDB: {e}")
        # Log the error for debugging
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Error retrieving chat history")
