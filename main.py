import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
#from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import CharacterTextSplitter
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
import json 
from pathlib import Path

# === LOAD REAL LEADS FROM KNOWLEDGE BASE ===
def load_real_leads():
    """Load leads extracted from knowledge base"""
    leads_file = Path("data/real_leads.json")
    
    if leads_file.exists():
        with open(leads_file, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        # Fallback: extract leads on the fly
        knowledge_dir = Path("knowledge")
        leads = []
        
        for file_path in knowledge_dir.glob("*.txt"):
            content = file_path.read_text(encoding="utf-8")
            
            # Simple extraction
            company_name = None
            for line in content.split('\n'):
                if line.strip().startswith("Company:"):
                    company_name = line.replace("Company:", "").strip()
                    break
            
            if company_name:
                # Add common hiring contacts
                leads.append({
                    "name": "Talent Acquisition",
                    "role": "Recruitment Manager",
                    "company": company_name,
                    "source": "knowledge_base"
                })
                leads.append({
                    "name": "HR Department",
                    "role": "Human Resources",
                    "company": company_name,
                    "source": "knowledge_base"
                })
        
        return leads[:5]  # Limit to 5 leads for testing

# === RAG SETUP ===

try:
    from langchain_huggingface import HuggingFaceEmbeddings
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
except Exception as e:
    print(f"Warning: Could not load HuggingFace embeddings: {e}")
    print("Using simpler local embeddings instead...")
    # Use a simpler local embedding method
    from langchain_core.embeddings import FakeEmbeddings
    embeddings = FakeEmbeddings(size=384)  # Local, no download needed

documents = []
for file_path in Path("knowledge").glob("*.txt"):
    text = file_path.read_text(encoding="utf-8")
    documents.append(Document(page_content=text, metadata={"source": file_path.name}))

text_splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
split_docs = text_splitter.split_documents(documents)

vectorstore = FAISS.from_documents(split_docs, embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

CONTACTED_FILE = Path("data/contacted.json")
if not CONTACTED_FILE.exists():
    CONTACTED_FILE.write_text("[]")

contacted = json.loads(CONTACTED_FILE.read_text())

load_dotenv()
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.6)

@tool
def search_company_tool(query: str) -> str:
    """Retrieve the most relevant information about a company from internal knowledge base."""
    docs = retriever.invoke(query)
    return "\n\n".join([f"From {doc.metadata['source']}:\n{doc.page_content}" for doc in docs])

llm_with_tools = llm.bind_tools([search_company_tool])

with open('prompts/system_prompt.txt', "r", encoding="utf-8") as f:
    system_prompt = f.read()

with open('outputs/leads.txt', 'w', encoding="utf-8") as f:
    f.write(" " * 40 + "=== FREELANCE LEAD-GEN AGENT RUN ===\n\n")

# === LOAD REAL LEADS ===
real_leads = load_real_leads()
print(f"Loaded {len(real_leads)} leads from knowledge base")

# Process each lead
for i, lead in enumerate(real_leads, 1):
    identifier = f"{lead['name']}@{lead['company']}"
    if identifier in contacted:
        print(f"Skipping {identifier} - already contacted")
        continue

    print(f"\nLead {i}/{len(real_leads)} — {lead['name']} @ {lead['company']}")
    print(f"Role: {lead['role']}")

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"""
        Goal: Write a perfect LinkedIn connection note + follow-up email.
        Lead: {lead['name']}, {lead['role']} at {lead['company']}
        My background: Experienced data engineer with expertise in Python, SQL, and cloud platforms.
        
        Use the search_company_tool to get detailed information about {lead['company']} 
        before crafting your message. Focus on:
        1. Recent company developments
        2. Their tech stack
        3. Hiring needs
        4. How my skills match their requirements
        """)
    ]

    print('Agent thinking...')

    while True:
        response = llm_with_tools.invoke(messages)
        
        if response.tool_calls:
            for tool_call in response.tool_calls:
                if tool_call['name'] == 'search_company_tool':
                    # Search for company-specific info
                    search_query = f"{lead['company']} hiring tech stack recent news"
                    result = search_company_tool.invoke(search_query)
                    print(f"\nRetrieved info about {lead['company']}")
                    messages.append(AIMessage(content=response.content, tool_calls=[tool_call]))
                    messages.append(HumanMessage(
                        content=f"Observation: Company information retrieved:\n{result}",
                        tool_call_id=tool_call['id']
                    ))
            continue
        
        else:
            print("\n" + "="*80)
            print("FINAL OUTPUT:")
            print("="*80)
            print(response.content)
            
            with open('outputs/leads.txt', 'a', encoding="utf-8") as f:
                f.write(f"\nLead {i}: {lead['name']} — {lead['role']} @ {lead['company']}\n")
                f.write(response.content.strip() + "\n")
                f.write("-"*80 + "\n")
            
            contacted.append(identifier)
            CONTACTED_FILE.write_text(json.dumps(contacted, indent=2))
            print(f"\nSaved {identifier} to contacted list")
            break

    print("-" * 80)

print(f"\nProcessing complete! Generated {len(real_leads)} personalized messages.")