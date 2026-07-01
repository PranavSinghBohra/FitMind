import httpx

PUBMED_SEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_FETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"

GOAL_QUERIES = {
    "weight loss": "weight loss exercise nutrition",
    "muscle gain": "muscle hypertrophy resistance training",
    "endurance": "endurance training cardiovascular fitness",
    "flexibility": "flexibility mobility stretching",
    "general fitness": "physical fitness exercise health benefits"
}

async def fetch(goal: str):
    query = GOAL_QUERIES.get(goal.lower(), "exercise fitness health")

    async with httpx.AsyncClient() as client:
        search_res = await client.get(
            PUBMED_SEARCH_URL,
            params={
                "db": "pubmed",
                "term": query,
                "retmax": 3,
                "retmode": "json",
                "sort": "relevance"
            },
            timeout=10.0
        )
        search_data = search_res.json()
        ids = search_data.get("esearchresult", {}).get("idlist", [])

        if not ids:
            return []

        fetch_res = await client.get(
            PUBMED_FETCH_URL,
            params={
                "db": "pubmed",
                "id": ",".join(ids),
                "retmode": "json"
            },
            timeout=10.0
        )
        fetch_data = fetch_res.json()

    papers = []
    uids = fetch_data.get("result", {}).get("uids", [])

    for uid in uids:
        paper = fetch_data["result"][uid]
        title = paper.get("title", "")
        year = paper.get("pubdate", "N/A")[:4]
        url = f"https://pubmed.ncbi.nlm.nih.gov/{uid}/"

        if not title:
            continue

        papers.append({
            "title": title,
            "finding": "Peer-reviewed research supporting this training methodology.",
            "url": url,
            "year": year
        })

    return papers