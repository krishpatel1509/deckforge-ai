"""
gemini_research.py — DeckForge AI v5.0 — Dual-Engine Research
New in v5:
  - tone parameter passed into PPT research prompt
  - language parameter for multilingual output
  - generate_slide_image_prompts rebuilt — topic-locked, no hallucinated portraits
"""

import json
import time
import hashlib
import re

from config import (
    GEMINI_API_KEY, GEMINI_MODEL, GEMINI_MAX_RETRIES,
    GEMINI_TEMPERATURE, GEMINI_TEMPERATURE_DATA, GEMINI_MAX_OUTPUT_TOKENS,
    CLAUDE_API_KEY, CLAUDE_MODEL, CLAUDE_MAX_TOKENS,
    GROQ_API_KEY,
    AUDIENCE_PROMPT_HINTS, EXCEL_TYPE_HINTS,
    TONE_OPTIONS, LANGUAGE_OPTIONS,
)

# -------------------------------------------------
# GEMINI SETUP (lazy — gRPC DLL may be blocked by Application Control)
# -------------------------------------------------
_genai = None
_model_creative = None
_model_precise = None

def _get_gemini_models():
    global _genai, _model_creative, _model_precise
    if _model_creative is not None:
        return _model_creative, _model_precise
    try:
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)

        _model_creative = genai.GenerativeModel(
            GEMINI_MODEL,
            generation_config=genai.GenerationConfig(
                temperature=GEMINI_TEMPERATURE,
                max_output_tokens=GEMINI_MAX_OUTPUT_TOKENS,
            ),
        )
        _model_precise = genai.GenerativeModel(
            GEMINI_MODEL,
            generation_config=genai.GenerationConfig(
                temperature=GEMINI_TEMPERATURE_DATA,
                max_output_tokens=GEMINI_MAX_OUTPUT_TOKENS,
            ),
        )
        _genai = genai
        return _model_creative, _model_precise
    except Exception:
        return None, None

# ─────────────────────────────────────────────
# CLAUDE SETUP
# ─────────────────────────────────────────────
_claude_client = None

def _get_claude_client():
    global _claude_client
    if _claude_client is None and CLAUDE_API_KEY:
        try:
            import anthropic
            _claude_client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)
        except ImportError:
            _claude_client = None
    return _claude_client


def _call_claude(prompt: str, max_tokens: int = CLAUDE_MAX_TOKENS) -> str | None:
    client = _get_claude_client()
    if client is None:
        return None
    try:
        message = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        if message.content:
            return message.content[0].text.strip()
        return None
    except Exception as e:
        raise RuntimeError(f"Claude error: {e}")


# ─────────────────────────────────────────────
# GROQ SETUP
# ─────────────────────────────────────────────
def _call_groq(prompt: str) -> str | None:
    if not GROQ_API_KEY:
        return None
    try:
        import requests as req
        response = req.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
            json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}],
                  "temperature": 0.7, "max_tokens": 4096},
            timeout=60,
        )
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"].strip()
        return None
    except Exception:
        return None


# ─────────────────────────────────────────────
# CACHE
# ─────────────────────────────────────────────
_cache: dict[str, dict] = {}

def _cache_key(prompt: str) -> str:
    return hashlib.md5(prompt.encode()).hexdigest()[:12]


# ─────────────────────────────────────────────
# JSON PARSING
# ─────────────────────────────────────────────
def _parse_json_response(text: str) -> dict:
    text = text.strip()
    for fence in ("```json", "```"):
        if text.startswith(fence):
            text = text[len(fence):]
            break
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    start, end = text.find("{"), text.rfind("}") + 1
    if start != -1 and end > start:
        try:
            return json.loads(text[start:end])
        except json.JSONDecodeError:
            pass

    cleaned = re.sub(r',\s*([}\]])', r'\1', text[start:end] if start != -1 else text)
    try:
        return json.loads(cleaned)
    except Exception:
        raise ValueError("AI returned invalid JSON. Please try again.")


# ─────────────────────────────────────────────
# VALIDATION
# ─────────────────────────────────────────────
def _validate_ppt_data(data: dict, slide_count: int) -> dict:
    data.setdefault("title", "Untitled Presentation")
    data.setdefault("subtitle", "")
    if not isinstance(data.get("slides"), list):
        data["slides"] = []
    if not isinstance(data.get("key_stats"), list):
        data["key_stats"] = []

    valid = []
    for slide in data["slides"]:
        if not isinstance(slide, dict):
            continue
        s = {
            "title": slide.get("title", f"Slide {len(valid)+1}"),
            "bullet_points": slide.get("bullet_points", slide.get("bullets", [])),
            "speaker_notes": str(slide.get("speaker_notes", "")),
            # Layout-specific fields — MUST be preserved
            "layout": slide.get("layout", "content"),
            "image_prompt": slide.get("image_prompt", ""),
            # Two-column layout
            "left_title": slide.get("left_title", ""),
            "left_bullets": slide.get("left_bullets", []),
            "right_title": slide.get("right_title", ""),
            "right_bullets": slide.get("right_bullets", []),
            # Stats layout
            "stats": slide.get("stats", []),
            # Timeline layout
            "milestones": slide.get("milestones", []),
            # Quote layout
            "quote": slide.get("quote", ""),
            "attribution": slide.get("attribution", ""),
            # Closing layout
            "subtitle": slide.get("subtitle", ""),
            "contact": slide.get("contact", ""),
        }
        if not isinstance(s["bullet_points"], list):
            s["bullet_points"] = [str(s["bullet_points"])]
        s["bullet_points"] = [str(b) for b in s["bullet_points"] if b]
        # Don't add fallback text — empty bullets are fine for stats/timeline/quote layouts
        valid.append(s)
    data["slides"] = valid
    return data


def _validate_excel_data(data: dict) -> dict:
    data.setdefault("title", "Data Report")
    data.setdefault("description", "")
    data.setdefault("summary", "")
    if not isinstance(data.get("sheets"), list):
        data["sheets"] = []

    valid = []
    for sheet in data["sheets"]:
        if not isinstance(sheet, dict):
            continue
        s = {
            "name": str(sheet.get("name", f"Sheet {len(valid)+1}"))[:31],
            "headers": sheet.get("headers", []),
            "data": sheet.get("data", []),
            "chart_type": sheet.get("chart_type"),
            "chart_title": sheet.get("chart_title", ""),
        }
        if not isinstance(s["headers"], list):
            s["headers"] = ["Column A", "Column B"]
        s["headers"] = [str(h) for h in s["headers"]]

        cleaned = []
        for row in s["data"]:
            if not isinstance(row, (list, tuple)):
                continue
            cr = []
            for val in row:
                if isinstance(val, str):
                    cv = val.replace("$", "").replace(",", "").replace("%", "").strip()
                    try:
                        cr.append(float(cv) if "." in cv else int(cv))
                    except ValueError:
                        cr.append(val)
                else:
                    cr.append(val)
            cleaned.append(cr)
        s["data"] = cleaned

        if s["chart_type"] not in ("bar", "line", "pie", None):
            s["chart_type"] = None
        valid.append(s)
    data["sheets"] = valid
    return data


# ─────────────────────────────────────────────
# GEMINI RETRY
# ─────────────────────────────────────────────
def _call_gemini_with_retry(model, prompt: str, max_retries: int = GEMINI_MAX_RETRIES,
                             use_cache: bool = True) -> str:
    key = _cache_key(prompt)
    if use_cache and key in _cache:
        return _cache[key]

    last_error = None
    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            if response.text:
                result = response.text.strip()
                if use_cache:
                    _cache[key] = result
                return result
            raise ValueError("Empty response")
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                msg = str(e).lower()
                time.sleep(15 if ("429" in str(e) or "quota" in msg or "rate" in msg) else 2 ** attempt)

    raise RuntimeError(f"Gemini failed after {max_retries} attempts. Last: {last_error}")


# ─────────────────────────────────────────────
# PPT RESEARCH  — v5: adds tone + language
# ─────────────────────────────────────────────
def research_topic_for_ppt(
    topic: str,
    audience: str = "General Public",
    slide_count: int = 10,
    additional_instructions: str = "",
    tone: str = "Professional",
    language: str = "English",
) -> dict:
    """
    Research a topic and structure it for a presentation.
    New params:
      tone     — key from TONE_OPTIONS (Professional / Casual / Inspirational…)
      language — key from LANGUAGE_OPTIONS (English / Hindi / Gujarati…)
    """
    audience_hint = AUDIENCE_PROMPT_HINTS.get(audience, "Adapt content for the specified audience.")
    tone_hint     = TONE_OPTIONS.get(tone, TONE_OPTIONS["Professional"])
    lang_name     = LANGUAGE_OPTIONS.get(language, "English")

    outline_prompt = f"""You are a world-class research analyst and presentation strategist.

TASK: Research the topic thoroughly and create a complete presentation.

TOPIC: {topic}
TARGET AUDIENCE: {audience}
NUMBER OF SLIDES: {slide_count}
OUTPUT LANGUAGE: {lang_name} — write ALL slide titles, bullet points, subtitles, and speaker notes in {lang_name}.
TONE: {tone} — {tone_hint}

AUDIENCE GUIDANCE: {audience_hint}

{f'ADDITIONAL INSTRUCTIONS: {additional_instructions}' if additional_instructions else ''}

IMPORTANT: Return ONLY valid JSON. No markdown fences. No explanation text.

Use this EXACT structure:
{{
    "title": "A compelling, specific presentation title (in {lang_name})",
    "subtitle": "A subtitle that adds context (in {lang_name})",
    "slides": [
        {{
            "title": "Slide Title (in {lang_name})",
            "layout": "content",
            "bullet_points": [
                "Concise point under 15 words with specific data",
                "Another point with a concrete example or number",
                "A third point that adds unique insight",
                "A fourth point with actionable takeaway"
            ],
            "speaker_notes": "2-3 sentences of deeper context (in {lang_name}).",
            "image_prompt": "2-4 word Pexels search query for this slide's image"
        }}
    ],
    "key_stats": [
        "Specific statistic with number and source",
        "Another data point with attribution"
    ]
}}

LAYOUT OPTIONS (choose the best layout for each slide's content):
- "title" — ONLY for slide 1 (big title + subtitle + optional image)
- "content" — standard bullet points + optional image on right (DEFAULT for most slides)
- "two_column" — comparison/pros-cons: add "left_title", "left_bullets", "right_title", "right_bullets"
- "stats" — big number metrics: add "stats": [{{"value": "$4.2T", "label": "Global Market Size", "change": "+23%"}}]
- "timeline" — roadmap/phases: add "milestones": [{{"date": "Q1 2025", "title": "Phase 1", "desc": "Launch MVP"}}]
- "quote" — testimonial/quote: add "quote": "..." and "attribution": "..."
- "chart" — data visualization: use "Label: value" format in bullet_points for auto-cards
- "closing" — ONLY for last slide (thank you + contact + key takeaways)

CRITICAL RULES:
1. Generate EXACTLY {slide_count} slides
2. Slide 1 MUST use layout "title"
3. Slide {slide_count} MUST use layout "closing"
4. Use AT LEAST 3 different layout types across the deck — NOT all "content"
5. Include a "stats" slide if the topic has quantitative data
6. Include a "two_column" slide for comparisons or pros/cons
7. Include a "timeline" slide if discussing phases, roadmaps, or history
8. Each slide: 3-5 bullet points, each under 15 words
9. Bullet points MUST be SPECIFIC — include numbers, percentages, names, dates
10. Speaker notes add VALUE beyond what's on the slide
11. Include at least 6 key_stats with sources
12. image_prompt should be 2-4 simple words for Pexels image search (e.g., "solar energy", "office technology")
13. ALL text content must be written in {lang_name}
14. Make the narrative flow logically from slide to slide
"""

    # Try Claude → Gemini → Groq
    engine_errors = {}
    _m_creative, _m_precise = _get_gemini_models()
    callers = [
        ("claude", _call_claude),
        ("gemini", lambda p: _call_gemini_with_retry(_m_creative, p) if _m_creative else None),
        ("groq",   _call_groq),
    ]
    for engine_name, caller in callers:
        try:
            raw = caller(outline_prompt)
            if not raw:
                engine_errors[engine_name] = "empty response"
                continue
            result = _parse_json_response(raw)
            result = _validate_ppt_data(result, slide_count)
            result["_engine"] = engine_name
            result["_language"] = language
            result["_tone"] = tone
            return result
        except Exception as e:
            engine_errors[engine_name] = str(e)
            continue

    details = " | ".join(f"{k}: {v}" for k, v in engine_errors.items())
    raise RuntimeError(f"All AI engines failed. Details: {details}")


# ─────────────────────────────────────────────
# EXCEL RESEARCH
# ─────────────────────────────────────────────
def research_topic_for_excel(
    topic: str,
    output_type: str = "Financial Model",
    additional_instructions: str = "",
) -> dict:
    type_hint = EXCEL_TYPE_HINTS.get(output_type, "Generate well-structured data.")

    prompt = f"""You are a senior data analyst and financial modelling expert.

TASK: Generate realistic, publication-quality structured data for an Excel spreadsheet.

TOPIC: {topic}
OUTPUT TYPE: {output_type}
TYPE-SPECIFIC GUIDANCE: {type_hint}

{f'ADDITIONAL INSTRUCTIONS: {additional_instructions}' if additional_instructions else ''}

IMPORTANT: Return ONLY valid JSON. No markdown fences. No explanation text.

Use this EXACT structure:
{{
    "title": "Descriptive Spreadsheet Title",
    "description": "One sentence describing what this spreadsheet contains",
    "sheets": [
        {{
            "name": "Sheet Tab Name (max 31 chars)",
            "headers": ["Column A", "Column B", "Column C"],
            "data": [
                ["Label", 1234, 56.78],
                ["Label2", 5678, 90.12]
            ],
            "chart_type": "bar",
            "chart_title": "Clear Chart Title"
        }}
    ],
    "summary": "3-5 key insights from this data, separated by periods."
}}

CRITICAL RULES:
1. Generate 2-3 sheets for complex topics, 1 for simple
2. Each sheet: 10-20 rows of data minimum
3. ALL numeric values must be actual JSON numbers (1234 not "$1,234")
4. Numbers must be internally consistent
5. chart_type: "bar", "line", "pie", or null
6. First column = category/label (text), remaining = numeric
7. Sheet names under 31 characters
8. Summary must reference specific numbers from the data
"""

    engine_errors = {}
    _m_creative, _m_precise = _get_gemini_models()
    callers = [
        ("claude", _call_claude),
        ("gemini", lambda p: _call_gemini_with_retry(_m_precise, p) if _m_precise else None),
        ("groq",   _call_groq),
    ]
    for engine_name, caller in callers:
        try:
            raw = caller(prompt)
            if not raw:
                engine_errors[engine_name] = "empty response"
                continue
            result = _parse_json_response(raw)
            result = _validate_excel_data(result)
            result["_engine"] = engine_name
            return result
        except Exception as e:
            engine_errors[engine_name] = str(e)
            continue

    details = " | ".join(f"{k}: {v}" for k, v in engine_errors.items())
    raise RuntimeError(f"All AI engines failed. Details: {details}")


# ─────────────────────────────────────────────
# IMAGE PROMPTS  — v5.1: fully topic-locked, domain-aware
# ─────────────────────────────────────────────

# ─────────────────────────────────────────────
# IMAGE SEARCH QUERIES — Optimized for Pexels API
# ─────────────────────────────────────────────

_STOP = {
    "and", "the", "of", "in", "for", "to", "a", "an", "with", "on", "at",
    "by", "is", "are", "be", "its", "our", "from", "this", "that", "their",
    "into", "as", "or", "not", "key", "overview", "introduction",
    "conclusion", "summary", "–", "-", "&", "how", "why", "what", "when",
    "will", "can", "has", "have", "had", "been",
}


def generate_slide_image_prompts(slides: list, topic: str = "") -> list:
    """
    Get image search queries for Pexels.
    1. Use AI-provided 'image_prompt' field if available
    2. Fallback to keyword extraction from slide title
    """
    topic_words = [w for w in topic.split() if w.lower() not in _STOP and len(w) > 2][:3]
    topic_q = " ".join(topic_words) if topic_words else "business"

    prompts = []
    for i, slide in enumerate(slides):
        # Prefer AI-generated image_prompt (from research JSON)
        ai_prompt = slide.get("image_prompt", "").strip()
        if ai_prompt and len(ai_prompt) > 2:
            prompts.append(ai_prompt)
            continue

        # Fallback: extract from title
        title = slide.get("title", "").replace('"', "").replace("'", "").strip()
        title_words = [w for w in title.split() if w.lower() not in _STOP and len(w) > 2][:3]

        layout = slide.get("layout", "content")
        if layout == "title" or i == 0:
            prompts.append(topic_q)
        elif layout == "closing" or i == len(slides) - 1:
            prompts.append(f"{topic_q} success future")
        elif layout in ("stats", "chart", "data"):
            prompts.append(f"{topic_q} data analytics")
        elif layout in ("timeline", "process", "roadmap"):
            prompts.append(f"{topic_q} roadmap planning")
        else:
            slide_q = " ".join(title_words[:2]) if title_words else topic_q
            prompts.append(f"{slide_q} {topic_words[0] if topic_words else 'professional'}")

    return prompts


# ─────────────────────────────────────────────
# CACHE UTILS
# ─────────────────────────────────────────────
def clear_cache():
    _cache.clear()

def get_cache_size() -> int:
    return len(_cache)