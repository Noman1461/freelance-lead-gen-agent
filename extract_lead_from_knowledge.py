# import json
# from pathlib import Path
# import re

# def extract_leads_from_knowledge():
#     knowledge_dir  = Path('knowledge')

#     leads = []

#     for file_path in knowledge_dir.glob('*.txt'):
#         content=file_path.read_text(encoding='utf-8')
#         company_name = None

#         # extract company name
#         for line in content.split('/n'):
#             if line.strip().startswith("Company"):
#                 company_name = line.replace("Company:","").strip()
#                 break
        
#         if not company_name:
#             continue

#         #extract hiring information
#         for line in content.split('/n'):
#             if "Hiring_status:" in line or "Hiring:" in line:
#                 hiring_section = True 
#                 continue


# extract_leads_from_knowledge.py
import json
from pathlib import Path
import re

def extract_leads_from_knowledge():
    """Extract potential leads from knowledge base files"""
    knowledge_dir = Path("knowledge")
    leads = []
    
    for file_path in knowledge_dir.glob("*.txt"):
        content = file_path.read_text(encoding="utf-8")
        company_name = None
        
        # Extract company name (first line after "Company: ")
        for line in content.split('\n'):
            if line.strip().startswith("Company:"):
                company_name = line.replace("Company:", "").strip()
                break
        
        if not company_name:
            continue  # Skip if no company name found
        
        # Extract hiring information
        hiring_section = False
        roles_to_extract = []
        
        for line in content.split('\n'):
            if "Hiring Status:" in line or "Hiring:" in line:
                hiring_section = True
                continue
            
            if hiring_section:
                if line.strip() and ":" in line:  # New section started
                    break
                # Look for role patterns
                if "Engineer" in line or "Manager" in line or "Executive" in line or "Scientist" in line:
                    # Extract role from line
                    role_match = re.search(r'[-•]\s*(.+?)(?:\s*\(|$)', line.strip())
                    if role_match:
                        role = role_match.group(1).strip()
                        roles_to_extract.append(role)
        
        # Create leads for each role found
        for role in roles_to_extract[:3]:  # Limit to 3 roles per company
            leads.append({
                "name": f"HR Manager",  # Generic contact name
                "role": role,
                "company": company_name,
                "source_file": file_path.name
            })
    
    return leads

# Save to a file
if __name__ == "__main__":
    leads = extract_leads_from_knowledge()
    print(f"Extracted {len(leads)} leads:")
    for lead in leads:
        print(f"  - {lead['role']} @ {lead['company']}")
    
    # Save to JSON file
    output_path = Path("data/real_leads.json")
    output_path.parent.mkdir(exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(leads, f, indent=2)
    
    print(f"\nSaved to {output_path}")