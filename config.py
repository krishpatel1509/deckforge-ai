"""
config.py — DeckForge AI v5.0 — Central Configuration
Adds: TONE_OPTIONS, LANGUAGE_OPTIONS, EXAMPLE_PROMPTS, SLIDE_IMAGE_STYLE
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────────
# API KEYS
# ─────────────────────────────────────────────
GEMINI_API_KEY     = os.getenv("GEMINI_API_KEY", "")
CLAUDE_API_KEY     = os.getenv("CLAUDE_API_KEY", "")
GROQ_API_KEY       = os.getenv("GROQ_API_KEY", "")
PEXELS_API_KEY     = os.getenv("PEXELS_API_KEY", "")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")

# ─────────────────────────────────────────────
# CLAUDE SETTINGS  (Primary research engine)
# ─────────────────────────────────────────────
CLAUDE_MODEL      = "claude-sonnet-4-20250514"
CLAUDE_MAX_TOKENS = 4096

# ─────────────────────────────────────────────
# OPENROUTER SETTINGS  (Fallback #2)
# ─────────────────────────────────────────────
OPENROUTER_MODEL = "meta-llama/llama-3.3-70b-instruct"   # Free & fast
# Other options:
# "deepseek/deepseek-chat-v3-0324"
# "google/gemini-2.0-flash-001"
# "mistralai/mistral-small-3.2-24b-instruct"

# ─────────────────────────────────────────────
# GEMINI SETTINGS  (Fallback #3)
# ─────────────────────────────────────────────
GEMINI_MODEL             = "gemini-2.5-flash"
GEMINI_MAX_RETRIES       = 1
GEMINI_TEMPERATURE       = 0.7
GEMINI_TEMPERATURE_DATA  = 0.3
GEMINI_MAX_OUTPUT_TOKENS = 8192

# ─────────────────────────────────────────────
# APP META
# ─────────────────────────────────────────────
APP_TITLE       = "DeckForge AI"
APP_ICON        = "⚡"
APP_VERSION     = "v5.0"
APP_DESCRIPTION = (
    "Transform any idea into polished presentations or data-rich spreadsheets "
    "— Glitch Syndicates."
)

# ─────────────────────────────────────────────
# PRESENTATION THEMES (15 themes)
# ─────────────────────────────────────────────
PPT_THEMES = {
    "Midnight Ember": {
        "id": "midnight_ember",
        "primary": "#FF6B35", "secondary": "#1A1A2E", "accent": "#F7C948",
        "bg": "#0F0F23", "text": "#E8E8E8", "font": "Outfit",
        "description": "Dark cinematic with warm amber accents",
        "preview_gradient": "linear-gradient(135deg, #1A1A2E 0%, #FF6B35 100%)",
    },
    "Arctic Frost": {
        "id": "arctic_frost",
        "primary": "#4ECDC4", "secondary": "#1B2838", "accent": "#45B7D1",
        "bg": "#F7F9FC", "text": "#1B2838", "font": "DM Sans",
        "description": "Clean icy blues with sharp contrast",
        "preview_gradient": "linear-gradient(135deg, #4ECDC4 0%, #45B7D1 100%)",
    },
    "Neon Circuit": {
        "id": "neon_circuit",
        "primary": "#A855F7", "secondary": "#0D0D0D", "accent": "#06FFA5",
        "bg": "#0A0A0A", "text": "#F0F0F0", "font": "JetBrains Mono",
        "description": "Cyberpunk tech with electric green highlights",
        "preview_gradient": "linear-gradient(135deg, #A855F7 0%, #06FFA5 100%)",
    },
    "Terracotta Sun": {
        "id": "terracotta_sun",
        "primary": "#C2703E", "secondary": "#3D2B1F", "accent": "#E8C547",
        "bg": "#FDF6EC", "text": "#3D2B1F", "font": "Fraunces",
        "description": "Warm earthy tones with golden warmth",
        "preview_gradient": "linear-gradient(135deg, #C2703E 0%, #E8C547 100%)",
    },
    "Ocean Depth": {
        "id": "ocean_depth",
        "primary": "#0077B6", "secondary": "#023E8A", "accent": "#00B4D8",
        "bg": "#CAF0F8", "text": "#03045E", "font": "Plus Jakarta Sans",
        "description": "Deep sea blues fading to aquamarine",
        "preview_gradient": "linear-gradient(135deg, #023E8A 0%, #00B4D8 100%)",
    },
    "Sakura Bloom": {
        "id": "sakura_bloom",
        "primary": "#D1477A", "secondary": "#6B2D5B", "accent": "#F4A7BB",
        "bg": "#FFF5F7", "text": "#4A1942", "font": "Nunito",
        "description": "Soft cherry blossom pinks with depth",
        "preview_gradient": "linear-gradient(135deg, #D1477A 0%, #F4A7BB 100%)",
    },
    "Emerald Executive": {
        "id": "emerald_executive",
        "primary": "#059669", "secondary": "#064E3B", "accent": "#34D399",
        "bg": "#F0FDF4", "text": "#064E3B", "font": "Georgia",
        "description": "Premium green for corporate and finance",
        "preview_gradient": "linear-gradient(135deg, #064E3B 0%, #34D399 100%)",
    },
    "Royal Indigo": {
        "id": "royal_indigo",
        "primary": "#6366F1", "secondary": "#312E81", "accent": "#818CF8",
        "bg": "#0F0A2E", "text": "#E0E7FF", "font": "Calibri",
        "description": "Deep indigo with electric violet glow",
        "preview_gradient": "linear-gradient(135deg, #312E81 0%, #818CF8 100%)",
    },
    "Charcoal Minimal": {
        "id": "charcoal_minimal",
        "primary": "#374151", "secondary": "#1F2937", "accent": "#9CA3AF",
        "bg": "#FFFFFF", "text": "#111827", "font": "Arial",
        "description": "Ultra-clean monochrome for serious topics",
        "preview_gradient": "linear-gradient(135deg, #374151 0%, #9CA3AF 100%)",
    },
    "Coral Energy": {
        "id": "coral_energy",
        "primary": "#F96167", "secondary": "#2F3C7E", "accent": "#F9E795",
        "bg": "#FFF5F5", "text": "#2F3C7E", "font": "Trebuchet MS",
        "description": "Bold coral meets navy — high energy vibes",
        "preview_gradient": "linear-gradient(135deg, #F96167 0%, #F9E795 100%)",
    },
    "Forest Moss": {
        "id": "forest_moss",
        "primary": "#2C5F2D", "secondary": "#1B3A1C", "accent": "#97BC62",
        "bg": "#F5F5F0", "text": "#1B3A1C", "font": "Palatino",
        "description": "Nature-inspired greens for sustainability topics",
        "preview_gradient": "linear-gradient(135deg, #2C5F2D 0%, #97BC62 100%)",
    },
    "Sunset Boulevard": {
        "id": "sunset_boulevard",
        "primary": "#E94560", "secondary": "#1A1A2E", "accent": "#F5A623",
        "bg": "#0F0F23", "text": "#ECECEC", "font": "Outfit",
        "description": "Dramatic sunset reds with golden accents",
        "preview_gradient": "linear-gradient(135deg, #1A1A2E 0%, #E94560 50%, #F5A623 100%)",
    },
    "Teal Trust": {
        "id": "teal_trust",
        "primary": "#028090", "secondary": "#00A896", "accent": "#02C39A",
        "bg": "#F0FDFA", "text": "#134E4A", "font": "DM Sans",
        "description": "Calming teal spectrum for healthcare and wellness",
        "preview_gradient": "linear-gradient(135deg, #028090 0%, #02C39A 100%)",
    },
    "Berry Cream": {
        "id": "berry_cream",
        "primary": "#6D2E46", "secondary": "#A26769", "accent": "#D4A373",
        "bg": "#FDF8F4", "text": "#3C1518", "font": "Nunito",
        "description": "Warm berry tones with creamy neutrals",
        "preview_gradient": "linear-gradient(135deg, #6D2E46 0%, #D4A373 100%)",
    },
    "Electric Blue": {
        "id": "electric_blue",
        "primary": "#2563EB", "secondary": "#1E3A8A", "accent": "#60A5FA",
        "bg": "#0B1120", "text": "#E2E8F0", "font": "Calibri",
        "description": "Bold blue tech — perfect for SaaS and startups",
        "preview_gradient": "linear-gradient(135deg, #1E3A8A 0%, #60A5FA 100%)",
    },
}

# ─────────────────────────────────────────────
# EXCEL THEMES (8 themes)
# ─────────────────────────────────────────────
EXCEL_THEMES = {
    "Corporate Blue": {
        "header_fill": "1B4F72", "header_font": "FFFFFF",
        "accent": "2E86C1", "alt_row": "EBF5FB", "border": "AED6F1",
    },
    "Forest Green": {
        "header_fill": "1E6B3A", "header_font": "FFFFFF",
        "accent": "27AE60", "alt_row": "EAFAF1", "border": "A9DFBF",
    },
    "Slate Minimal": {
        "header_fill": "2C3E50", "header_font": "FFFFFF",
        "accent": "7F8C8D", "alt_row": "F2F3F4", "border": "BDC3C7",
    },
    "Sunset Warm": {
        "header_fill": "A93226", "header_font": "FFFFFF",
        "accent": "E74C3C", "alt_row": "FDEDEC", "border": "F5B7B1",
    },
    "Royal Purple": {
        "header_fill": "4A1A6B", "header_font": "FFFFFF",
        "accent": "7C3AED", "alt_row": "F3E8FF", "border": "C4B5FD",
    },
    "Ocean Teal": {
        "header_fill": "0D4F4F", "header_font": "FFFFFF",
        "accent": "14B8A6", "alt_row": "F0FDFA", "border": "99F6E4",
    },
    "Midnight Gold": {
        "header_fill": "1C1C2E", "header_font": "F7C948",
        "accent": "F59E0B", "alt_row": "FFFBEB", "border": "FDE68A",
    },
    "Cherry Bold": {
        "header_fill": "990011", "header_font": "FFFFFF",
        "accent": "FF1744", "alt_row": "FFF0F0", "border": "FFCDD2",
    },
}

# ─────────────────────────────────────────────
# SLIDE COUNT OPTIONS
# ─────────────────────────────────────────────
SLIDE_COUNT_OPTIONS = {
    "Quick (5-7 slides)": 6,
    "Standard (8-12 slides)": 10,
    "Detailed (13-18 slides)": 15,
}

# ─────────────────────────────────────────────
# AUDIENCE PRESETS
# ─────────────────────────────────────────────
AUDIENCE_PRESETS = [
    "Investors / VCs",
    "Executive Leadership",
    "Technical Team",
    "Students / Academic",
    "General Public",
    "Sales Prospects",
    "Board of Directors",
    "Custom",
]

AUDIENCE_PROMPT_HINTS = {
    "Investors / VCs": "Focus on market opportunity, TAM/SAM/SOM, unit economics, growth metrics, competitive moat, and return potential.",
    "Executive Leadership": "Lead with strategic impact and bottom-line outcomes. Concise executive summary style. Highlight risks and recommendations.",
    "Technical Team": "Include architecture details, technical specifications, implementation timelines. Don't shy away from jargon.",
    "Students / Academic": "Use clear explanations with examples. Define key terms. Include references to papers or textbooks where relevant.",
    "General Public": "Keep language simple and accessible. Use analogies and real-world examples. Avoid jargon.",
    "Sales Prospects": "Lead with pain points and solutions. Include ROI projections, competitive advantages, and clear CTAs.",
    "Board of Directors": "Focus on governance, strategic alignment, risk assessment, financial performance. Formal language.",
}

# ─────────────────────────────────────────────
# NEW: TONE OPTIONS
# ─────────────────────────────────────────────
TONE_OPTIONS = {
    "Professional": "Use formal, precise, business-appropriate language. Avoid casual phrasing.",
    "Casual & Friendly": "Use conversational, approachable language. Short sentences. Friendly tone.",
    "Inspirational": "Use motivating, energetic language. Paint a compelling vision. Emphasize impact and possibility.",
    "Academic": "Use scholarly tone with citations where possible. Structured argumentation. Evidence-based.",
    "Sales / Persuasive": "Use persuasive language. Highlight benefits over features. Create urgency. Strong CTAs.",
}

# ─────────────────────────────────────────────
# NEW: LANGUAGE OPTIONS
# ─────────────────────────────────────────────
LANGUAGE_OPTIONS = {
    "English": "English",
    "Hindi (हिंदी)": "Hindi",
    "Gujarati (ગુજરાતી)": "Gujarati",
    "Marathi (मराठी)": "Marathi",
    "Tamil (தமிழ்)": "Tamil",
    "Spanish": "Spanish",
    "French": "French",
    "German": "German",
    "Arabic": "Arabic",
    "Chinese (Simplified)": "Simplified Chinese",
    "Japanese": "Japanese",
}

# ─────────────────────────────────────────────
# NEW: EXAMPLE PROMPTS  (shown as clickable pills in the UI)
# ─────────────────────────────────────────────
EXAMPLE_PROMPTS_PPT = [
    ("🌿", "Climate Change in Gandhinagar City — Sustainability Goals 2030"),
    ("⚡", "Electric Vehicle Market in India — Opportunities & Challenges 2025"),
    ("🚀", "AI Startup Pitch Deck — Series A Fundraise"),
    ("🏙️", "Smart City Infrastructure — Ahmedabad Urban Development Plan"),
    ("💊", "Digital Health Revolution — Telemedicine Trends Post-COVID"),
    ("☀️", "Solar Energy Adoption in Gujarat — Policy & Business Case"),
]

EXAMPLE_PROMPTS_EXCEL = [
    ("📊", "E-commerce Revenue Breakdown for a DTC Fashion Brand Q1-Q4 2024"),
    ("💰", "SaaS Financial Model — MRR, Churn, CAC, LTV Dashboard"),
    ("🏭", "Competitive Analysis — Top 6 EV Manufacturers Global Market Share"),
    ("📈", "Startup Budget Planner — Seed to Series A Expense Tracker"),
    ("🌾", "Agricultural Output by District — Gujarat Crop Yield 2023-24"),
    ("🏥", "Hospital Operations Dashboard — Beds, Occupancy, Revenue"),
]

# ─────────────────────────────────────────────
# EXCEL OUTPUT TYPES
# ─────────────────────────────────────────────
EXCEL_OUTPUT_TYPES = [
    "Financial Model",
    "Market Analysis",
    "Competitive Comparison",
    "Project Tracker",
    "Sales Dashboard Data",
    "E-Commerce Metrics",
    "Budget Planner",
    "Custom Dataset",
]

EXCEL_TYPE_HINTS = {
    "Financial Model": "Include revenue streams, COGS, gross margin, operating expenses, EBITDA, net income, cash flow. Show monthly or quarterly progression with growth rates.",
    "Market Analysis": "Include market size (TAM/SAM/SOM), growth rates, market share by player, regional breakdown, and trend indicators.",
    "Competitive Comparison": "Compare 4-8 competitors across features, pricing, market share, strengths/weaknesses. Include a scoring matrix.",
    "Project Tracker": "Include task names, owners, start/end dates, status (% complete), priority levels, and dependencies.",
    "Sales Dashboard Data": "Include pipeline stages, deal values, win rates, sales rep performance, monthly targets vs actuals.",
    "E-Commerce Metrics": "Include GMV, orders, AOV, conversion rate, CAC, LTV, return rate, traffic sources, product category breakdowns.",
    "Budget Planner": "Include budget categories, allocated vs actual spend, variance, monthly breakdown, department-level splits.",
    "Custom Dataset": "Generate well-structured data appropriate to the topic with clear column types and relationships.",
}