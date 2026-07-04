import urllib.request
import json
import os

API_KEY = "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"
TAVILY_URL = "https://api.tavily.com/search"

TOPICS = {
    'finance': 'latest finance and global economy news',
    'tech': 'latest technology and software news',
    'ai': 'latest artificial intelligence and machine learning news',
    'geopolitics': 'latest geopolitics and international relations news',
    'investments': 'latest stock market and investing news',
    'mutualfunds': 'latest mutual funds and index funds news'
}

def fetch_tavily_news(query):
    payload = {
        "api_key": API_KEY,
        "query": query,
        "topic": "news",
        "days": 3,
        "max_results": 10
    }
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(TAVILY_URL, data=data, headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            res = json.loads(response.read().decode('utf-8'))
            return res.get('results', [])
    except Exception as e:
        print(f"Error fetching Tavily for '{query}': {e}")
        return []

def run_agent(includes=""):
    all_articles = []
    
    inc_query = ""
    if includes:
        incs = [x.strip() for x in includes.split(",") if x.strip()]
        if incs:
            inc_query = " " + " ".join(incs)

    for cat, base_query in TOPICS.items():
        q = base_query + inc_query
        print(f"Agent searching: {q}")
        results = fetch_tavily_news(q)
        
        for r in results:
            all_articles.append({
                "id": r.get("url"),
                "title": r.get("title"),
                "desc": r.get("content", ""),
                "link": r.get("url"),
                "image": r.get("image_url", ""),
                "source": "Tavily Search",
                "date": r.get("published_date", ""),
                "category": cat
            })
            
    # Deduplicate
    seen = set()
    deduped = []
    for a in all_articles:
        if a["id"] not in seen:
            seen.add(a["id"])
            deduped.append(a)
            
    output_path = os.path.join(os.path.dirname(__file__), "news_data.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(deduped, f, indent=2)
        
    print(f"Agent finished. Saved {len(deduped)} articles.")
    return len(deduped)

if __name__ == "__main__":
    import sys
    inc = sys.argv[1] if len(sys.argv) > 1 else ""
    run_agent(inc)
