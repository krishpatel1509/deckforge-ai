# ⚡ DeckForge AI

**AI Agent that generates presentations or Excel files from plain-language goals.**

Built with Claude AI (research) + Gamma AI (design) + Streamlit (interface)

---

## Quick Start (5 minutes)

### 1. Install Python dependencies

```bash
cd deckforge_ai
pip install -r requirements.txt
pip install python-pptx   # needed for fallback PPT generation
```

### 2. Set up API keys

```bash
cp .env.example .env
```

Edit `.env` and add your keys:

```
CLAUDE_API_KEY=sk-ant-api03-...     # Required — get from console.anthropic.com
GAMMA_API_KEY=your_gamma_key        # Optional — falls back to built-in engine
```

### 3. Run the app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`

---

## Project Structure

```
deckforge_ai/
├── app.py                 # Main Streamlit app — hero page, routing, UI
├── claude_research.py     # Claude API for topic research & data generation
├── gamma_ppt.py           # Gamma AI integration + python-pptx fallback
├── excel_generator.py     # openpyxl Excel generation with themes & charts
├── ui_components.py       # Custom CSS, hero section, styled components
├── config.py              # API keys, themes, constants
├── requirements.txt       # Python dependencies
├── .env.example           # Template for environment variables
└── README.md              # This file
```

## Pipeline Flow

```
User Input (topic + preferences)
       │
       ▼
Claude AI Research ──────────► Structured JSON
       │                            │
       ├── PPT Mode ────────► Gamma AI ──► .pptx download
       │                    (or fallback)
       │
       └── Excel Mode ─────► openpyxl ───► .xlsx download
```

## Features

- **6 presentation themes**: Midnight Ember, Arctic Frost, Neon Circuit, Terracotta Sun, Ocean Depth, Sakura Bloom
- **4 Excel themes**: Corporate Blue, Forest Green, Slate Minimal, Sunset Warm
- **Auto-generated charts** in Excel (bar, line, pie)
- **Speaker notes** in every presentation slide
- **Key statistics** extracted from research
- **Generation history** in the sidebar
- **Animated dark UI** with floating particles

---

## Hackathon Roadmap

| Phase | Hours | Focus |
|-------|-------|-------|
| 1 | 0–3 | Setup & architecture (THIS IS DONE ✅) |
| 2 | 3–9 | Hero page & UI polish |
| 3 | 9–16 | Claude research engine tuning |
| 4 | 16–24 | Gamma PPT + Excel generation |
| 5 | 24–30 | Integration & end-to-end testing |
| 6 | 30–36 | Demo prep & deployment |
