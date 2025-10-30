# embeddings.py
import os
from pathlib import Path
import uuid
import math
from typing import List, Optional
import fitz  # PyMuPDF
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
import tiktoken

# CONFIG (can be overridden by env or caller)
DEFAULT_EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
DEFAULT_COLLECTION = os.getenv("QDRANT_COLLECTION", "documents")
DEFAULT_QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
DEFAULT_QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", None)

# Load model once globally (lazy)
_model = None

def get_model(model_name: str = DEFAULT_EMBED_MODEL) -> SentenceTransformer:
    global _model
    if _model is None:
        print(f"Loading embedding model: {model_name}")
        _model = SentenceTransformer(model_name)
    return _model

def get_qdrant_client(url: str = DEFAULT_QDRANT_URL, api_key: Optional[str] = DEFAULT_QDRANT_API_KEY) -> QdrantClient:
    if api_key:
        return QdrantClient(url=url, api_key=api_key)
    return QdrantClient(url=url)

def read_pdf(file_path: str) -> str:
    """Extract text from PDF file using PyMuPDF."""
    try:
        text_parts = []
        doc = fitz.open(file_path)
        for page in doc:
            text_parts.append(page.get_text("text"))
        return "\n".join(text_parts).strip()
    except Exception as e:
        print(f"Error reading PDF {file_path}: {e}")
        raise

def chunk_text_by_tokens(text: str, chunk_size: int = 200, overlap: int = 20, model_name: str = "cl100k_base") -> List[str]:
    """
    Chunk text into overlapping chunks based on tokens for better semantic coherence.
    """
    if not text:
        return []
    
    # Initialize the tokenizer
    try:
        encoding = tiktoken.get_encoding(model_name)
    except Exception:
        # Fallback to character-based chunking if tokenizer is not available
        print("Warning: Tokenizer not available, falling back to character-based chunking")
        return chunk_text_by_chars(text, chunk_size * 4, overlap * 4)  # Approximate 4 chars per token
    
    # Encode the text into tokens
    tokens = encoding.encode(text)
    chunks = []
    
    # Create chunks of tokens
    for i in range(0, len(tokens), chunk_size - overlap):
        # Get the token slice
        token_chunk = tokens[i:i + chunk_size]
        # Decode back to text
        text_chunk = encoding.decode(token_chunk)
        if text_chunk.strip():
            chunks.append(text_chunk.strip())
        
        # Break if we've reached the end
        if i + chunk_size >= len(tokens):
            break
    
    return chunks

def chunk_text_by_chars(text: str, chunk_size: int = 800, overlap: int = 128) -> List[str]:
    """
    Original character-based chunking as fallback.
    """
    if not text:
        return []
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + chunk_size, n)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 128) -> List[str]:
    """
    Chunk text into overlapping chunks.
    Uses token-based chunking for better semantic coherence.
    """
    # Try token-based chunking first
    token_chunks = chunk_text_by_tokens(text, chunk_size // 4, overlap // 4)  # Approximate 4 chars per token
    if token_chunks:
        return token_chunks
    # Fallback to character-based chunking
    return chunk_text_by_chars(text, chunk_size, overlap)

def ensure_collection(client: QdrantClient, collection_name: str, vector_size: int):
    """Create or recreate collection if needed. Uses cosine distance."""
    print(f"Ensuring collection '{collection_name}' exists with vector size {vector_size}")
    # If exists and vector size differs, recreate; otherwise create if missing.
    try:
        info = client.get_collection(collection_name=collection_name)
        current_size = info.vectors_config.size
        if current_size != vector_size:
            print(f"Collection exists but vector size mismatch ({current_size} != {vector_size}). Recreating.")
            client.recreate_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
            )
    except Exception as e:
        # Not found or other; create
        print(f"Error checking/recreating collection: {e}")
        client.recreate_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )


def create_embeddings(
    pdf_dir: str,
    qdrant_url: str = DEFAULT_QDRANT_URL,
    qdrant_api_key: Optional[str] = DEFAULT_QDRANT_API_KEY,
    collection_name: str = DEFAULT_COLLECTION,
    embed_model_name: str = DEFAULT_EMBED_MODEL,
    chunk_size: int = 800,
    chunk_overlap: int = 128,
    batch_size: int = 128,
) -> None:
    """
    Walk pdf_dir (recursively), read PDFs, chunk them, embed each chunk and upsert to Qdrant in batches.
    """
    try:
        model = get_model(embed_model_name)
        client = get_qdrant_client(qdrant_url, qdrant_api_key)
        vector_dim = model.get_sentence_embedding_dimension()
        ensure_collection(client, collection_name, vector_dim)
    except Exception as e:
        print(f"Error initializing model or Qdrant client: {e}")
        return

    # ✅ recursively collect PDFs
    try:
        pdf_files = list(Path(pdf_dir).rglob("*.pdf"))
    except Exception as e:
        print(f"Error scanning PDF directory {pdf_dir}: {e}")
        return

    total_chunks = 0
    points_batch = []

    for pdf_path in pdf_files:
        filename = pdf_path.name
        rel_path = str(pdf_path.relative_to(pdf_dir))  # so you know folder structure
        print(f"Processing: {rel_path}")
        try:
            text = read_pdf(str(pdf_path))
        except Exception as e:
            print(f"  ⚠️ Failed to read {filename}: {e}")
            continue

        chunks = chunk_text(text, chunk_size=chunk_size, overlap=chunk_overlap)
        print(f"  → {len(chunks)} chunks")
        total_chunks += len(chunks)

        # Use the configurable batch_size parameter instead of fixed 32
        for i in range(0, len(chunks), batch_size):
            sub = chunks[i:i+batch_size]
            try:
                vectors = model.encode(sub, show_progress_bar=False)
                for chunk_text_, vector in zip(sub, vectors):
                    pts = PointStruct(
                        id=str(uuid.uuid4()),
                        vector=vector.tolist() if hasattr(vector, "tolist") else list(vector),
                        payload={
                            "content": chunk_text_,
                            "file": filename,
                            "path": rel_path,   # ✅ store relative folder path also
                        },
                    )
                    points_batch.append(pts)

                if len(points_batch) >= batch_size:
                    try:
                        client.upsert(collection_name=collection_name, points=points_batch)
                        print(f"  Upserted batch of {len(points_batch)} points")
                        points_batch = []
                    except Exception as e:
                        print(f"  ⚠️ Error upserting batch: {e}")
            except Exception as e:
                print(f"  ⚠️ Error encoding/embedding chunks: {e}")
                continue

    # Upload any remaining points
    if points_batch:
        try:
            client.upsert(collection_name=collection_name, points=points_batch)
            print(f"Upserted final batch of {len(points_batch)} points")
        except Exception as e:
            print(f"  ⚠️ Error upserting final batch: {e}")

    print(f"Done. Total PDFs processed: {len(pdf_files)}. Total chunks approx: {total_chunks}")