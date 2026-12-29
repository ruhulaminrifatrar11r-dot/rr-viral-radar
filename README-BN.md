# RR Viral Radar v1.0 — Foundation Build

এই প্যাকেজটি v0.2-এর local-first dashboard-এর পরবর্তী foundation build। এতে আছে:
- Responsive dashboard এবং পুরোনো v0.2 JSON backup import/export
- Manual topic, competitor, research note ও performance log
- FastAPI backend starter
- Google News RSS headline discovery endpoint (`/api/trends`)
- Transparent weighted score endpoint (`/api/score`)
- Health check (`/api/health`)

## গুরুত্বপূর্ণ সীমাবদ্ধতা
এটি এখনো সম্পূর্ণ AI Viral Research Engine নয়। Google News RSS headline মানেই Google Trends search volume, audience demand বা viral trend নয়। YouTube Data API, YouTube Analytics OAuth, AI provider integration, database sync ও automated scheduler এখনো যুক্ত হয়নি। কোনো ভুয়া score বা trend দেখানো হয় না।

## Frontend
`index.html` ফাইলটি GitHub Pages-এ root-এ রাখো। Settings → Backend Connection-এ deployed backend URL বসাতে হবে।

## Backend locally run
Python 3.10+:
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```
তারপর browser-এ `http://127.0.0.1:8000/api/health` এবং `http://127.0.0.1:8000/docs` খুলে পরীক্ষা করো।

## Render deploy
এই repository-র root-এ `render.yaml` রাখলে Render Blueprint দিয়ে backend deploy শুরু করা যায়। Free service ঘুমিয়ে যেতে পারে এবং প্রথম request ধীর হতে পারে। `CORS_ORIGINS` environment variable-এ তোমার GitHub Pages origin সেট করো (উদাহরণ: `https://USERNAME.github.io`)।

## GitHub Pages upload
বর্তমান v0.2-এর ফাইল overwrite করার আগে JSON backup রাখবে। এই ZIP-এর `index.html` এবং `backend/` ফোল্ডার আপলোড করো। Backend folder ও `render.yaml` root-এ থাকতে হবে। `README-BN.md`-কে চাইলে `README.md` নামে আপলোড করতে পারো।

## Data compatibility
v0.2-এর `rr_topics`, `rr_competitors`, `rr_research`, `rr_performances` localStorage keys ও JSON backup structure বিবেচনায় import compatibility রাখা হয়েছে। তবুও update-এর আগে backup রেখে দেবে।
