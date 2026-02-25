# 🏥 MoPT Clinical Training AI — POC

**AI-Powered Adaptive Clinical Simulation Platform**

Built by: Chinonso Victoria Olekanma  
Purpose: Proof of Concept for MoPT Limited AI/ML Engineer Application

---

## What This Does

This POC demonstrates the core AI intelligence layer of MoPT's clinical training platform:

- **Adaptive Learning Engine** — Scenarios adjust difficulty based on trainee performance in real time
- **Skills Index Tracking** — Weighted performance score (0–100) updated after every answer
- **GPT-4 Clinical Tutor** — Personalised supervisor-style feedback generated after each scenario
- **Performance Analytics** — Progress charts, strong/weak topic identification, session summaries
- **Clinical Scenarios** — Paediatrics, Neonatology, Emergency Medicine — directly relevant to MoPT's focus

---

## Tech Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| AI Feedback | OpenAI GPT-4 API |
| Scoring & Adaptive Logic | Python (scikit-learn, numpy) |
| Analytics & Charts | Plotly |
| Deployment | Streamlit Cloud |

---

## How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/OlekanmaVictoria/mopt-clinical-ai-poc
cd mopt-clinical-ai-poc
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up your OpenAI API key
Create a `.env` file:
```
OPENAI_API_KEY=your-openai-api-key-here
```

### 4. Run the app
```bash
streamlit run app.py
```

---

## Deploying to Streamlit Cloud

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Under **App Settings > Secrets**, add:
```
OPENAI_API_KEY = "your-openai-api-key-here"
```
5. Deploy

---

## Project Structure

```
mopt_poc/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Dependencies
├── utils/
│   ├── scenarios.py        # Clinical scenarios data & engine
│   ├── scoring.py          # Skills Index & adaptive difficulty
│   └── feedback.py         # GPT-4 feedback generator
└── .streamlit/
    └── config.toml         # Theme configuration
```

---

## AI Skills Demonstrated

✅ Applied ML (scoring, adaptive logic)  
✅ NLP & LLM integration (GPT-4)  
✅ Production deployment (Streamlit Cloud)  
✅ User modelling & personalisation (adaptive learning)  
✅ Metrics & analytics (Skills Index, topic analysis)  
✅ Healthcare domain relevance  
✅ Real-time adaptive feedback  

---

*This POC represents the AI intelligence layer that would sit beneath MoPT's VR simulation platform.*
