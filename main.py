import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage,AIMessage
from data.fake_leads import fake_leads, my_background
from tools.search_tool import search_company

import json 
from pathlib import Path

CONTACTED_FILE = Path("data/contacted.json")
if not CONTACTED_FILE.exists():
    CONTACTED_FILE.write_text("[]")

contacted = json.loads(CONTACTED_FILE.read_text())

load_dotenv() # load the api key

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.6)

@tool
def search_company_tool(company_name: str) -> str:
    """Search for more information about a company."""
    return search_company(company_name)

llm_with_tools = llm.bind_tools([search_company_tool])

with open('prompts/system_prompt.txt',"r", encoding="utf-8") as f:
    system_prompt = f.read()

with open('outputs/leads.txt', 'w', encoding="utf-8") as f:
    f.write(" "*40 + "=== FREELANCE LEAD-GEN AGENT RUN ===\n\n")

# Fake lead — in real life this would come from a CSV
for i, lead in enumerate(fake_leads, 1):

    identifier = f"{lead['name']}@{lead['company']}"
    if identifier in contacted:
        print(f"skipping {identifier}- already contacted")
        continue

    print(f"\nLead {i}/3 — {lead['name']} @ {lead['company']}")

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"""
        Goal: Write a perfect LinkedIn connection note + follow-up.
        Lead: {lead['name']}, {lead['role']} at {lead['company']}
        My background: {my_background}
        You have access to the tool 'search_company_tool' — use it.
        """)
    ]

    print('Agent thinking...')

    while True:
        response = llm_with_tools.invoke(messages)
        # If model wants to use tool → execute it
        if response.tool_calls:
            for tool_call in response.tool_calls:
                if tool_call['name'] == 'search_company_tool':
                    result = search_company_tool.invoke(tool_call['args'])
                    print(f"Tool result: {result}")
                    messages.append(AIMessage(content=response.content, tool_calls=[tool_call]))
                    messages.append(HumanMessage(content=f"Observation: {result}", tool_call_id=tool_call['id']))
            continue  # go back to model with new info
        
        # No more tool calls → final answer
        else:
            print("\nFINAL OUTPUT:\n")
            print(response.content)
            with open('outputs/leads.txt', 'a', encoding="utf-8") as f:
                f.write(f"Lead {i}: {lead['name']} — {lead['company']}\n")
                f.write(response.content.strip() +  "\n")
                f.write("-"*80 + "\n\n")
                
            contacted.append(identifier)
            CONTACTED_FILE.write_text(json.dumps(contacted, indent=2))
            print(f"Saved {identifier} to contacted list")
            break

    print("-" * 80)


