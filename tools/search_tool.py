def search_company(company_name: str) -> str:
    """Fake search — in the future this will call Google/SerpAPI"""
    fake_results = {
        "NeoAnalytics": "• 2024 revenue ~$4M\n• Hiring 3 data roles this quarter\n• Glassdoor 4.7 stars",
        "HealthFlow AI": "• Just raised $25M Series B\n• Expanding engineering team by 10 people\n• Using LLMs for medical notes",
        "LearnFast EdTech": "• Bootstrapped & profitable\n• Looking for freelance data engineers for new assessment engine"
    }
    return fake_results.get(company_name, "No extra info found.")