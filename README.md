# Freelance Lead-Gen Agent (Agentic AI Portfolio Project)

Built from scratch in <48 hours while learning agentic AI from zero.

## What it does
- Takes a list of fake LinkedIn-style leads (name, role, company)
- Uses ReAct loop + real tool calling to research each company
- Generates highly personalized connection notes + follow-up messages
- Saves everything to file
- Never contacts the same person twice (persistent JSON memory)

## Tech stack
- Python + LangChain
- Groq (Llama-3.1-70B instant) – free tier
- ReAct agent pattern with tool binding
- Zero external scraping → 100 % ethical & ban-proof

## How to run
```bash
pip install -r requirements.txt
cp .env.example .env   # add your GROQ_API_KEY
python main.py
