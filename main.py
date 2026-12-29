from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from urllib.parse import quote
import os, requests, xml.etree.ElementTree as ET, json, re
from datetime import datetime, timezone

APP_VERSION = "1.1.0-ai-foundation"
APP_NAME = "RR Viral Radar API"

app = FastAPI(title=APP_NAME, version=APP_VERSION)

origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[x.strip() for x in origins],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

NEWS_QUERY = "Bangladesh OR বিশ্ব OR technology OR economy OR geopolitics"

def fetch_news(region: str = "BD", q: Optional[str] = None, limit: int = 30):
    query = q or (NEWS_QUERY if region.upper() == "BD" else "world news OR technology OR economy")
    url = f"https://news.google.com/rss/search?q={quote(query)}&hl=bn&gl=BD&ceid=BD:bn"
    try:
        response = requests.get(
            url, timeout=18,
            headers={"User-Agent": "RR-Viral-Radar/1.1"}
        )
        response.raise_for_status()
        root = ET.fromstring(response.content)
        items = []
        for item in root.findall(".//item")[:limit]:
            source_node = item.find("source")
            items.append({
                "title": item.findtext("title", ""),
                "url": item.findtext("link", ""),
                "published": item.findtext("pubDate", ""),
                "source": source_node.text if source_node is not None else "Google News RSS",
            })
        return query, items
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"News feed unavailable: {type(exc).__name__}")
    except ET.ParseError:
        raise HTTPException(status_code=502, detail="News feed returned invalid XML")

@app.get("/api/health")
def health():
    return {
        "ok": True,
        "version": APP_VERSION,
        "time": datetime.now(timezone.utc).isoformat(),
        "feeds": "Google News RSS",
        "ai_configured": bool(os.getenv("GEMINI_API_KEY")),
    }

@app.get("/api/trends")
def trends(region: str = "BD", q: Optional[str] = None):
    query, items = fetch_news(region, q)
    return {
        "region": region, "query": query, "count": len(items), "items": items,
        "disclaimer": "RSS headlines are discovery signals, not Google Trends search volume, audience demand, or verified viral scores."
    }

class ScoreInput(BaseModel):
    audience_demand: int = Field(default=0, ge=0, le=15)
    trend_velocity: int = Field(default=0, ge=0, le=15)
    bangladesh_relevance: int = Field(default=0, ge=0, le=10)
    click_potential: int = Field(default=0, ge=0, le=15)
    storytelling: int = Field(default=0, ge=0, le=15)
    content_gap: int = Field(default=0, ge=0, le=10)
    evergreen_demand: int = Field(default=0, ge=0, le=5)
    evidence_strength: int = Field(default=0, ge=0, le=10)
    feasibility: int = Field(default=0, ge=0, le=5)

WEIGHTS = {
    "audience_demand": 15, "trend_velocity": 15, "bangladesh_relevance": 10,
    "click_potential": 15, "storytelling": 15, "content_gap": 10,
    "evergreen_demand": 5, "evidence_strength": 10, "feasibility": 5
}

@app.post("/api/score")
def score(data: ScoreInput):
    values = data.model_dump()
    total = sum(values[k] for k in WEIGHTS)
    return {
        "score": total, "max_score": 100,
        "breakdown": {k: {"score": values[k], "max": WEIGHTS[k]} for k in WEIGHTS},
        "label": "Manual evidence-based score",
        "warning": "This is not an AI prediction or guarantee of virality."
    }

def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="Gemini API key is not configured on the server.")
    try:
        from google import genai
        return genai.Client(api_key=api_key)
    except Exception:
        raise HTTPException(status_code=503, detail="Gemini SDK could not be initialized. Check backend dependencies.")

@app.get("/api/ai/status")
def ai_status():
    return {
        "configured": bool(os.getenv("GEMINI_API_KEY")),
        "model": os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
        "feature": "AI analysis of Google News RSS headlines",
        "note": "Configured means an API key is present; it does not guarantee quota or model access."
    }

@app.get("/api/ai/top5")
def ai_top5(region: str = "BD", q: Optional[str] = None):
    """
    Phase 1 AI research: fetch current Google News RSS headlines and ask Gemini
    to rank promising Bangladesh-first video topics. It does not claim to
    measure search volume or verify facts independently.
    """
    query, items = fetch_news(region, q, limit=30)
    if not items:
        raise HTTPException(status_code=502, detail="No news headlines were returned for AI analysis.")

    client = get_gemini_client()
    model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

    compact_items = [
        {"id": i, "title": x["title"], "source": x["source"], "published": x["published"]}
        for i, x in enumerate(items)
    ]

    prompt = f"""
তুমি RR Viral Radar-এর বাংলা YouTube Topic Research Analyst।
লক্ষ্য: বাংলাদেশের দর্শকের জন্য ৮-১২ মিনিটের তথ্যভিত্তিক explainer/infotainment ভিডিওর সম্ভাবনাময় বিষয় নির্বাচন।

নিচের Google News RSS শিরোনামগুলোই তোমার ইনপুট। এগুলোকে পূর্ণাঙ্গ আর্টিকেল হিসেবে ধরে নিও না।
শুধু শিরোনাম দেখে নিশ্চিত তথ্য, search volume, audience demand বা virality দাবি করবে না।
প্রতিটি নির্বাচনে ইনপুটের এক বা একাধিক source id ব্যবহার করবে। কোনো source id বানাবে না।
একই ঘটনার কাছাকাছি শিরোনাম থাকলে duplicate topic একত্র করবে।
সর্বোচ্চ ৫টি বিষয় দেবে; যথেষ্ট ভালো বিষয় না থাকলে ৫টির কম দেবে।
শুধু sensational কিন্তু তথ্য-স্বল্প, বিভ্রান্তিকর, অতিরিক্ত স্থানীয় ক্ষুদ্র ঘটনা বা ভিডিও বানানোর মতো গল্প নেই—এমন বিষয় বাদ দেবে।
Score হবে প্রাথমিক editorial opportunity score (১০০), বাস্তব ভাইরাল হওয়ার probability নয়।
স্কোরে relevance, curiosity, storytelling potential, freshness, source support ও production feasibility বিবেচনা করো।
যে বিষয়গুলোর জন্য পূর্ণ তথ্য যাচাই দরকার, সেটি স্পষ্টভাবে বলবে।

অবশ্যই valid JSON object ফেরত দেবে, Markdown code fence নয়। Shape:
{{
  "topics": [
    {{
      "title": "বাংলা শিরোনাম",
      "category": "ক্যাটাগরি",
      "score": 0,
      "stage": "Emerging অথবা Growing অথবা Peak অথবা Declining অথবা Unclear",
      "risk": "Low অথবা Medium অথবা High",
      "angle": "ভিডিওর আলাদা দৃষ্টিভঙ্গি",
      "hook": "ভিডিওর সম্ভাব্য প্রথম ১-২ বাক্যের হুক",
      "reason": "কেন বিষয়টি বিবেচ্য এবং কী সীমাবদ্ধতা আছে",
      "source_ids": [0],
      "verification_tasks": ["কোন তথ্য প্রকাশের আগে যাচাই করতে হবে"]
    }}
  ],
  "overall_note": "এই ফলাফলের সীমাবদ্ধতা বাংলায়"
}}

RSS query: {query}
Headlines:
{json.dumps(compact_items, ensure_ascii=False)}
"""

    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "temperature": 0.2,
            },
        )
        raw = response.text or ""
        data = json.loads(raw)
    except HTTPException:
        raise
    except Exception as exc:
        # Do not expose API keys or raw provider payloads to the browser.
        raise HTTPException(
            status_code=502,
            detail=f"Gemini request failed ({type(exc).__name__}). Check model access, API quota, and Render logs."
        )

    raw_topics = data.get("topics", [])
    if not isinstance(raw_topics, list):
        raise HTTPException(status_code=502, detail="Gemini returned an unexpected topic format.")

    results = []
    for topic in raw_topics[:5]:
        if not isinstance(topic, dict):
            continue
        ids = topic.get("source_ids", [])
        if not isinstance(ids, list):
            ids = []
        source_refs = []
        for source_id in ids:
            if isinstance(source_id, int) and 0 <= source_id < len(items):
                source_refs.append(items[source_id])
        try:
            score_value = max(0, min(100, int(topic.get("score", 0))))
        except (TypeError, ValueError):
            score_value = 0
        results.append({
            "title": str(topic.get("title", ""))[:220],
            "category": str(topic.get("category", "Uncategorized"))[:80],
            "score": score_value,
            "stage": str(topic.get("stage", "Unclear"))[:30],
            "risk": str(topic.get("risk", "Medium"))[:20],
            "angle": str(topic.get("angle", ""))[:1200],
            "hook": str(topic.get("hook", ""))[:800],
            "reason": str(topic.get("reason", ""))[:1800],
            "sources": source_refs,
            "verification_tasks": topic.get("verification_tasks", [])[:8] if isinstance(topic.get("verification_tasks", []), list) else [],
            "score_type": "AI preliminary editorial opportunity score"
        })

    return {
        "ok": True,
        "region": region,
        "query": query,
        "model": model,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(results),
        "topics": results,
        "overall_note": str(data.get("overall_note", "প্রাথমিক বিশ্লেষণ; প্রকাশের আগে প্রতিটি তথ্য যাচাই করতে হবে।")),
        "limitations": [
            "AI এই পর্যায়ে RSS headline ও source metadata বিশ্লেষণ করছে; পূর্ণ article verification করছে না।",
            "Score search volume বা ভাইরাল হওয়ার probability নয়।",
            "Google News RSS Google Trends data নয়।"
        ]
    }
