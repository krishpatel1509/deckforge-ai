# ⚡ DeckForge AI

### AI Agent That Generates Presentations & Excel Files From Plain Language

> Describe any topic → AI researches it → Get a polished `.pptx` or `.xlsx` with real images in seconds.

---

## 🎯 What It Does

DeckForge AI is an intelligent agent that takes a **plain-language goal** and produces **ready-to-use files**:

- **Presentations (.pptx)** — 8 slide layouts, real Pexels photos, speaker notes, key statistics
- **Excel Sheets (.xlsx)** — Formulas, charts, conditional formatting, KPI dashboard

No templates. No manual work. Just describe what you need.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│                  STREAMLIT UI                     │
│   Navbar → Hero → Mode Select → Input → Download │
└──────────────────────┬──────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────┐
│         TRIPLE AI RESEARCH ENGINE                │
│   Claude → Gemini 2.5 Flash → Groq Llama 3.3   │
│   • Audience-aware prompts                       │
│   • Layout type per slide                        │
│   • JSON validation & auto-repair                │
└──────────┬───────────────────────┬──────────────┘
           │                       │
           ▼                       ▼
┌──────────────────┐   ┌──────────────────────────┐
│  PPT GENERATOR   │   │    EXCEL GENERATOR        │
│  • 8 layouts     │   │  • Cover sheet            │
│  • Pexels images │   │  • SUM formulas           │
│  • 15 themes     │   │  • Data bars + charts     │
│  • Stats cards   │   │  • KPI dashboard          │
│  • Timeline      │   │  • 8 themes               │
└──────────────────┘   └──────────────────────────┘
```

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/krishpatel1509/deckforge-ai.git
cd deckforge-ai
pip install -r requirements.txt
```

### 2. Add API Keys

Create a `.env` file:

```
GEMINI_API_KEY=your_gemini_key        # Required — free at https://ai.google.dev
CLAUDE_API_KEY=your_claude_key        # Optional — better research quality
GROQ_API_KEY=your_groq_key           # Optional — fallback engine
PEXELS_API_KEY=your_pexels_key       # Optional — real stock photos
GAMMA_API_KEY=
```

### 3. Run

```bash
streamlit run app.py
```

---

## 📁 Project Structure

```
deckforge-ai/
├── app.py                 # Main app — UI, routing, generation pipeline
├── gemini_research.py     # Triple AI engine (Claude → Gemini → Groq)
├── gamma_ppt.py           # 8-layout PPT generator + Pexels images
├── excel_generator.py     # Excel with formulas, charts, KPI dashboard
├── ui_components.py       # Dark forge UI, navbar, footer, mobile CSS
├── config.py              # API keys, 15 PPT themes, 8 Excel themes
├── requirements.txt       # Python dependencies
├── .gitignore             # Keeps .env out of git
└── README.md              # This file
```

---

## ✨ Features

### 8 PPT Slide Layouts
- **Title** — dramatic opening with image
- **Content** — bullets + image on right
- **Two Column** — side-by-side comparison cards
- **Stats** — big number metric cards with change indicators
- **Timeline** — horizontal roadmap with milestones
- **Quote** — large testimonial with attribution
- **Chart** — data visualization card grid
- **Closing** — thank you with contact info

### 15 PPT Themes
Midnight Ember, Arctic Frost, Neon Circuit, Terracotta Sun, Ocean Depth, Sakura Bloom, Emerald Executive, Royal Indigo, Charcoal Minimal, Coral Energy, Forest Moss, Sunset Boulevard, Teal Trust, Berry Cream, Electric Blue

### Excel Generation
- Cover sheet with styled title
- SUM formulas in totals row
- Data bars + color scale conditional formatting
- Top-3 green / Bottom-3 red highlighting
- Auto charts (bar, line, pie, area)
- KPI Dashboard with metric cards
- 8 color themes

### AI Engine
- Triple fallback: Claude → Gemini → Groq
- Audience-aware prompts (8 presets)
- Multi-language support (11 languages)
- Tone control (Professional, Casual, Academic, etc.)
- Response caching

### Mobile Responsive
- Full mobile support with responsive CSS
- Touch-friendly buttons and navigation
- Adapted layouts for small screens

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Streamlit + Custom CSS |
| AI Research | Claude + Gemini 2.5 Flash + Groq Llama 3.3 |
| Images | Pexels API (200 req/hr) |
| PPT Engine | python-pptx (8 layouts) |
| Excel Engine | openpyxl (formulas + charts) |
| Deployment | Streamlit Cloud + GitHub |

---

## 👥 Team

**Glitch Syndicates** — Built by Krish Patel

## 📄 License

MIT License — free to use, modify, and distribute.

