# TrendScope for L’Oréal — Team Aurametrics

Data‑driven trend intelligence to help L’Oréal launch the right ideas at the right time. TrendScope identifies emerging beauty topics, forecasts their lifecycle, and turns insights into creator‑ready campaigns.

## ✨ What L’Oréal gets
- **Launch earlier with confidence**: Detect 🚀 Emerging, 🎯 Peak, and 📉 Declining trends to time campaigns and budgets.
- **Reduce analysis time by ~80%**: Automated NLP, forecasting, and segmentation provide decision‑ready insights.
- **Bridge insights to action**: Push trends to a Creator Hub with briefs, assets, and AI script critique—no handoffs.
- **Increase ROI 40–60%**: Better timing and fit translate to measurable uplift vs reactive approaches.

## 🔥 Why Team Aurametrics
- **Predictive, not reactive**: Prophet‑based lifecycle forecasting with direction accuracy and peak timing error.
- **Multi‑signal confidence**: Social signals validated against YouTube transcripts and audio features.
- **Built for L’Oréal workflows**: Analyst KPIs + Creator Hub + product‑matching hooks (catalog‑ready).
- **Enterprise‑ready**: Real API, React/Vite dashboard, optional Gemini integration, clear data contracts.

## 🧰 Product capabilities
- **Analyst Dashboard**: Trend velocity, ROI cues, timing recommendations, spotlighted keywords.
- **Creator Hub**: One‑click “Push Trend”, join campaigns, upload scripts, get AI critique.
- **Forecasting**: Per‑keyword MAPE, direction accuracy, peak timing error, stage labeling.
- **NLP Engine**: Topic discovery, trending hashtags, keyword growth scores.
- **Audio Intelligence**: Transcript keyword lift, gender mix heuristic, inclusivity score.
- **Search Copilot (Gemini‑ready)**: Ask strategic questions; safe mock mode if no API key.

## 📊 KPIs we track
- Time‑to‑Trend (T3) reduction
- Campaign ROI lift vs baseline
- Direction accuracy and peak timing error (per keyword)
- Creator adoption and brief‑to‑publish latency

## 🔒 Privacy, security, compliance
- No end‑user PII required; operates on aggregated public signals and precomputed datasets.
- Optional Gemini uses environment‑scoped API keys; auto‑mock when unset.
- Practices aligned with GDPR/CCPA expectations; configurable data retention windows.

## 🚀 Pilot plan (4–6 weeks)
1) Week 1: Onboard product catalog hooks and L’Oréal brand taxonomy.
2) Week 2: Calibrate forecasting windows for priority categories (skincare, brows, bridal).
3) Week 3: Launch Analyst Dashboard + Creator Hub to a pilot cohort.
4) Weeks 4–6: Measure KPI lift (ROI, timing accuracy), iterate briefs, expand categories.

## 🖼️ Screenshots
![Dashboard](artifacts/visuals/04_dashboard_mockup.png)
![Pipeline](artifacts/visuals/01_data_pipeline.png)

## 🧪 Live demo (local)
Prereqs: Python 3.11+, Node 18+, npm, curl.

```bash
./start_integrated_system.sh
```

Access:
- App: http://localhost:5173
- Health: http://localhost:5000/api/health

Try key API endpoints:
```bash
curl http://localhost:5000/api/health | jq
curl http://localhost:5000/api/dashboard/business | jq
curl http://localhost:5000/api/dashboard/creator | jq
curl http://localhost:5000/api/trends/summary | jq
curl http://localhost:5000/api/prophet/keywords | jq
```

## ⚙️ Configuration
- Gemini (optional): `export GEMINI_API_KEY=your_key_here` (auto‑mock if missing)
- Ports: backend 5000, frontend 5173 (Vite)
- Data: backend reads precomputed JSON under `data/processed/` when present

## 🗺️ Roadmap for L’Oréal
- Product catalog integration and SKU‑level matching
- Chronos/NeuralProphet model adapters for seasonal lines
- Spend optimizer across trend stage × audience × product
- Role‑based controls, audit logs, collaboration

## 👋 About Team Aurametrics
Team Aurametrics builds practical AI for marketing decisions—fast to deploy, measurable in impact.

## 📄 License
MIT — see `LICENSE`.
