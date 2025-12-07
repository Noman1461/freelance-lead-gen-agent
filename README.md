# Freelance Lead-Gen Agent (Agentic AI + RAG Demo)

Built from zero to working ReAct + RAG agent in <5 days while learning agentic AI from scratch.

## What it does
- Processes a list of target leads (name, role, company)
- Autonomously decides if it needs more information
- Uses a real RAG retriever (FAISS + HuggingFace embeddings) over a local knowledge base
- Calls tools, incorporates retrieved documents, and generates highly personalized LinkedIn outreach
- Persists memory (JSON) so it never contacts the same person twice
- Saves all output to file

## Core Agentic Patterns Implemented
- ReAct (Reason + Act) loop
- Tool calling & execution
- Retrieval-Augmented Generation (RAG) with vector store
- Persistent memory across runs
- Clean separation of prompts, data, tools, and knowledge

## Tech Stack
- Python + LangChain
- Groq (Llama-3.1-70B instant) – free tier
- FAISS vector store + HuggingFace embeddings (all-MiniLM-L6-v2)
- Zero web scraping → 100% ethical and ban-proof

## How to run
```bash
pip install -r requirements.txt
cp .env.example .env          # add your GROQ_API_KEY
python main.py