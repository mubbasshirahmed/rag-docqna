# DocQA – RAG-Powered Document Q&A

A **production-ready Retrieval-Augmented Generation (RAG) system** built with **FastAPI, FAISS, LangChain, and GPT-4** that answers questions strictly from provided documents, enabling **grounded, low-hallucination responses**.

---

## What this does

- Indexes PDF documents into a vector store
- Retrieves relevant context using semantic search
- Injects retrieved context into GPT-4
- Returns document-grounded answers with source references

Designed as a **backend GenAI service**, not a UI demo.

---

## Tech Stack

- **Backend**: FastAPI  
- **LLM**: OpenAI GPT-4  
- **Embeddings**: text-embedding-3-small  
- **Vector DB**: FAISS (local, persistent)  
- **RAG Orchestration**: LangChain  
- **Validation**: Pydantic  

---

## High-Level Flow

PDF Documents
→ Text Chunking
→ OpenAI Embeddings
→ FAISS Vector Store

User Question
→ Similarity Search (Top-K)
→ Context Injection
→ GPT-4
→ Answer + Sources

---

## Key Features

- Retrieval-Augmented Generation (RAG)
- Hallucination reduction via context-constrained prompting
- Source attribution (document + page)
- FastAPI REST API with auto-generated docs
- Modular, production-ready backend design

---

![Query Response Screenshot](images/query1.png) (images/response1.png) (images/query2.png) (images/response2.png)

