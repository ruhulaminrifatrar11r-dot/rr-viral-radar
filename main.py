from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from urllib.parse import quote
import os, requests, xml.etree.ElementTree as ET
from datetime import datetime, timezone

APP_VERSION = "1.0.0-foundation"
app = FastAPI(title="RR Viral Radar API", version=APP_VERSION)
origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in origins], allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["*"])

@app.get("/api/health")
def health():
    return {"ok": True, "version": APP_VERSION, "time": datetime.now(timezone.utc).isoformat(), "feeds": "Google News RSS"}

@app.get("/api/trends")
def trends(region: str = "BD", q: Optional[str] = None):
    # RSS headlines are discovery signals, not verified search-volume or virality metrics.
    query = q or ("Bangladesh OR বিশ্ব OR technology OR economy OR geopolitics" if region.upper() == "BD" else "world news OR technology OR economy")
    url = f"https://news.google.com/rss/search?q={quote(query)}&hl=bn&gl=BD&ceid=BD:bn"
    try:
        response = requests.get(url, timeout=18, headers={"User-Agent": "RR-Viral-Radar/1.0"})
        response.raise_for_status()
        root = ET.fromstring(response.content)
        items = []
        for item in root.findall(".//item")[:30]:
            items.append({"title": item.findtext("title", ""), "url": item.findtext("link", ""), "published": item.findtext("pubDate", ""), "source": (item.find("source").text if item.find("source") is not None else "Google News RSS")})
        return {"region": region, "query": query, "count": len(items), "items": items, "disclaimer": "RSS headlines are not Google Trends search volume, audience demand, or verified viral scores."}
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"News feed unavailable: {type(exc).__name__}")
    except ET.ParseError:
        raise HTTPException(status_code=502, detail="News feed returned invalid XML")

class ScoreInput(BaseModel):
    audience_demand: int = 0
    trend_velocity: int = 0
    bangladesh_relevance: int = 0
    click_potential: int = 0
    storytelling: int = 0
    content_gap: int = 0
    evergreen_demand: int = 0
    evidence_strength: int = 0
    feasibility: int = 0

WEIGHTS = {"audience_demand":15,"trend_velocity":15,"bangladesh_relevance":10,"click_potential":15,"storytelling":15,"content_gap":10,"evergreen_demand":5,"evidence_strength":10,"feasibility":5}
@app.post("/api/score")
def score(data: ScoreInput):
    values = data.model_dump()
    for key, maximum in WEIGHTS.items():
        if not 0 <= values[key] <= maximum:
            raise HTTPException(status_code=422, detail=f"{key} must be between 0 and {maximum}")
    total = sum(values[k] for k in WEIGHTS)
    return {"score": total, "max_score": 100, "breakdown": {k: {"score": values[k], "max": WEIGHTS[k]} for k in WEIGHTS}, "label": "Manual evidence-based score", "warning": "This is not an AI prediction or guarantee of virality."}
