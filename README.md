# RR Viral Radar — The RR Report

Mobile-first, installable PWA prototype for managing YouTube topic research.

## Included in v0.2
- Responsive dark intelligence dashboard
- Daily Top 5 topic desk with manual viral score, trend stage and risk
- Topic states: saved, watchlist and selected
- Competitor video research log
- Deep Research workspace for source, confidence and notes
- Manual YouTube performance log (views, CTR, AVD, retention)
- Topic search/archive
- JSON export/import backup
- PWA manifest, app icon and offline cache service worker
- Local browser storage; no paid API required

## Important limitations
This is a local-first prototype. It does not yet collect live trends, run AI scoring, fetch competitor metrics, or connect to YouTube Analytics. Those integrations require carefully selected APIs, credentials, and quota-aware automation. Do not treat manually entered scores as verified predictions.

## Publish with GitHub Pages
1. Create a public GitHub repository named `rr-viral-radar`.
2. Upload all files in this folder to the repository root (not the ZIP itself).
3. Open Settings → Pages.
4. Under Build and deployment, choose Deploy from a branch.
5. Select `main` and `/ (root)`, then Save.
6. Wait for GitHub Pages to publish the URL shown on that page.
7. Open the URL in Android Chrome → menu → Add to Home screen / Install app.

## Data and privacy
Topics and logs are stored in the browser's localStorage on the device/browser used. They are not synced between devices. Export JSON backups regularly. Clearing browser site data may erase records.
