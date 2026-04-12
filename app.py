"""
app.py — DeckForge AI v5.0 — Main Application
New features wired in:
  ✦ Example prompt pills (one-click topic fill)
  ✦ Tone selector (Professional / Casual / Inspirational / Academic / Sales)
  ✦ Language selector (11 languages incl. Hindi, Gujarati)
  ✦ Live slide preview thumbnails after generation
  ✦ Generation stats card (time, engine, slides, images, language, tone)
  ✦ All session state preserved correctly
"""

import streamlit as st
import time
import re

from config import (
    APP_TITLE, APP_ICON, PPT_THEMES, EXCEL_THEMES,
    SLIDE_COUNT_OPTIONS, AUDIENCE_PRESETS, EXCEL_OUTPUT_TYPES,
    GEMINI_API_KEY, GEMINI_MODEL, CLAUDE_API_KEY,
    EXAMPLE_PROMPTS_PPT, EXAMPLE_PROMPTS_EXCEL,
    LANGUAGE_OPTIONS,
)
from ui_components import (
    inject_custom_css, render_navbar, render_hero, render_mode_selector,
    render_theme_picker, render_theme_preview, render_excel_theme_preview,
    render_pipeline_progress, render_status_card, render_result_banner,
    render_particles, render_sidebar_brand, render_sidebar_pipeline,
    render_help_section, render_footer,
    render_example_prompts, render_tone_selector, render_language_selector,
    render_gen_stats, render_slide_previews,
    render_live_ticker, render_demo_examples, render_error_card,
)
from gemini_research import (
    research_topic_for_ppt, research_topic_for_excel,
    get_cache_size, generate_slide_image_prompts,
)
from gamma_ppt import (
    generate_presentation,
    generate_slide_images,
    render_slide_previews as make_thumbnails,
    get_image_debug_info,
)
from excel_generator import generate_excel


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def _safe_filename(text: str, ext: str) -> str:
    clean = re.sub(r'[^\w\s-]', '', text[:50]).strip()
    clean = re.sub(r'[\s]+', '_', clean)
    return f"{clean or 'deckforge_output'}.{ext}"


def _friendly_error(error: Exception) -> str:
    msg = str(error)
    if "429" in msg or "quota" in msg.lower():
        return "⏳ **Rate limit reached** — Wait 1-2 minutes and try again."
    elif "404" in msg:
        return f"🔌 **Model not found** — Check `GEMINI_MODEL` in config.py."
    elif "api key" in msg.lower() or "403" in msg:
        return "🔑 **Auth failed** — Check your API keys in the .env file."
    elif "json" in msg.lower():
        return "📄 **Parse error** — Click Generate again to retry."
    elif "timeout" in msg.lower():
        return "⏱️ **Timeout** — Try a simpler topic."
    return f"❌ **Error:** {msg}"


def _fmt_dur(s: float) -> str:
    return f"{int(s//60)}m {s%60:.0f}s" if s >= 60 else f"{s:.1f}s"


# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="collapsed",
)
inject_custom_css()
render_particles()

# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
_defaults = {
    "generated_file": None,
    "research_data": None,
    "generation_method": None,
    "last_duration": None,
    "history": [],
    "show_help": False,
    "ppt_topic": "",
    "excel_topic": "",
    "slide_thumbnails": [],
    # Outline editor state
    "outline_ready": False,
    "outline_confirmed": False,
    "outline_topic": "",
    "outline_theme": "",
    "outline_audience": "",
    "outline_language": "",
    "outline_tone": "",
    "outline_additional": "",
    "outline_slide_images": None,
    # Demo trigger state
    "demo_trigger_ppt": False,
    "demo_trigger_xl": False,
    # Example pill trigger state
    "example_trigger_ppt": False,
    "example_trigger_xl": False,
    "demo_audience": "General Public",
    "demo_slide_count": 10,
    "demo_tone": "Professional",
    "demo_language": "English",
    "demo_theme": "Midnight Ember",
    "demo_output_type": "Financial Model",
    "demo_excel_theme": "Corporate Blue",
}
for k, v in _defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    render_sidebar_brand()
    render_sidebar_pipeline()

    st.markdown('<div class="section-header">Status</div>', unsafe_allow_html=True)
    if CLAUDE_API_KEY:
        st.success("Claude AI: Connected (Primary)", icon="✅")
    else:
        st.warning("Claude AI: Not set", icon="⚠️")
    if GEMINI_API_KEY:
        st.success("Gemini AI: Connected (Fallback)", icon="✅")
    else:
        st.info("Gemini AI: Not set (optional)", icon="ℹ️")

    st.markdown('<div class="section-header">Tech Stack</div>', unsafe_allow_html=True)
    st.markdown(
        f"""<div style="font-family:var(--font-mono);font-size:0.76rem;color:var(--text-3);line-height:1.9;">
        <div><span style="color:var(--ember);">▸</span> Claude AI — primary research</div>
        <div><span style="color:var(--teal);">▸</span> {GEMINI_MODEL} — fallback</div>
        <div><span style="color:var(--gold);">▸</span> Pollinations — AI images</div>
        <div><span style="color:var(--text-2);">▸</span> python-pptx + openpyxl</div>
        <div><span style="color:var(--teal);">▸</span> 11 languages supported</div>
        <div><span style="color:var(--ember);">▸</span> Live slide preview</div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="section-header">Engine</div>', unsafe_allow_html=True)
    st.markdown(
        f"""<div style="font-family:var(--font-mono);font-size:0.68rem;color:var(--text-3);line-height:2;">
        <div>Retries: 3 · Backoff: exponential</div>
        <div>Cached: {get_cache_size()} · Validation: ON</div>
        <div>Image fix: v5 topic-locked</div>
    </div>""", unsafe_allow_html=True)

    if st.session_state.history:
        st.markdown('<div class="section-header">Recent</div>', unsafe_allow_html=True)
        for item in reversed(st.session_state.history[-5:]):
            icon  = "🎯" if item["type"] == "ppt" else "📊"
            color = "var(--ember)" if item["type"] == "ppt" else "var(--teal)"
            dur   = f" · {item.get('duration','')}" if item.get('duration') else ""
            eng   = f" · {item.get('engine','')}" if item.get('engine') else ""
            lang  = f" · {item.get('language','')}" if item.get('language') else ""
            st.markdown(
                f"""<div style="padding:8px 12px;background:var(--forge-surface);border-radius:var(--radius-sm);margin:4px 0;font-size:0.76rem;border:1px solid var(--forge-border);">
                <span style="color:{color};">{icon}</span>
                <span style="color:var(--text-2);margin-left:4px;">{item['topic'][:35]}…</span>
                <br><span style="font-family:var(--font-mono);font-size:0.6rem;color:var(--text-3);">{item['time']}{eng}{lang}{dur}</span>
            </div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
render_navbar()
render_hero()
mode = render_mode_selector()
st.markdown("<div style='margin-bottom:1.5rem'></div>", unsafe_allow_html=True)

# ── Demo examples banner ─────────────────────────────────────────────────
selected_demo = render_demo_examples()
if selected_demo:
    if selected_demo["type"] == "ppt":
        st.session_state.ppt_topic         = selected_demo["topic"]
        st.session_state.demo_audience     = selected_demo.get("audience", "General Public")
        st.session_state.demo_slide_count  = selected_demo.get("slide_count", 10)
        st.session_state.demo_tone         = selected_demo.get("tone", "Professional")
        st.session_state.demo_language     = selected_demo.get("language", "English")
        st.session_state.demo_theme        = selected_demo.get("theme", "Midnight Ember")
        st.session_state.demo_trigger_ppt  = True
        st.session_state.mode              = "ppt"
    else:
        st.session_state.excel_topic       = selected_demo["topic"]
        st.session_state.demo_output_type  = selected_demo.get("output_type", "Financial Model")
        st.session_state.demo_excel_theme  = selected_demo.get("theme", "Corporate Blue")
        st.session_state.demo_trigger_xl   = True
        st.session_state.mode              = "excel"
    st.rerun()

st.markdown("---")

# ─────────────────────────────────────────────
# OUTLINE EDITOR  (called after research, before build)
# ─────────────────────────────────────────────

def _render_outline_editor(rd: dict):
    """
    Interactive slide outline editor.
    User can edit titles, bullet points, reorder via ↑↓, add/remove slides.
    Confirms → sets outline_confirmed = True → triggers Phase C build.
    """
    slides = rd.get("slides", [])

    st.markdown("""
    <div style="background:var(--forge-surface);border:1px solid rgba(255,107,53,0.25);
         border-radius:14px;padding:20px 24px;margin-bottom:1.2rem;">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:4px;">
        <span style="font-size:1.25rem;">✏️</span>
        <span style="font-family:var(--font-display);font-size:1.1rem;font-weight:700;
              color:var(--text-1);">Review & Edit Outline</span>
        <span style="font-family:var(--font-mono);font-size:0.65rem;color:var(--ember);
              background:rgba(255,107,53,0.1);border:1px solid rgba(255,107,53,0.2);
              padding:2px 10px;border-radius:100px;margin-left:4px;">STEP 2 OF 4</span>
      </div>
      <p style="font-family:var(--font-body);font-size:0.82rem;color:var(--text-3);margin:0;">
        AI has drafted your outline. Edit titles, bullets, reorder or remove slides — then confirm to build.
      </p>
    </div>
    """, unsafe_allow_html=True)

    # Presentation title & subtitle
    c1, c2 = st.columns([3, 2])
    with c1:
        rd["title"] = st.text_input("Presentation title", value=rd.get("title", ""),
                                     key="oe_title")
    with c2:
        rd["subtitle"] = st.text_input("Subtitle", value=rd.get("subtitle", ""),
                                        key="oe_subtitle")

    st.markdown("---")
    st.markdown(
        '<p style="font-family:var(--font-mono);font-size:0.65rem;'
        'color:var(--text-3);letter-spacing:1px;text-transform:uppercase;'
        'margin-bottom:0.5rem;">Slides — click to expand & edit</p>',
        unsafe_allow_html=True,
    )

    # Per-slide editors
    to_delete = []
    for idx, slide in enumerate(slides):
        num   = idx + 1
        total = len(slides)
        label = f"Slide {num} — {slide.get('title', '')[:55]}"

        with st.expander(label, expanded=(idx == 0)):
            col_title, col_btns = st.columns([5, 1])
            with col_title:
                slides[idx]["title"] = st.text_input(
                    "Slide title", value=slide.get("title", ""),
                    key=f"oe_t_{idx}")
            with col_btns:
                st.markdown("<br>", unsafe_allow_html=True)
                btn_row = st.columns(3)
                # Move up
                if btn_row[0].button("↑", key=f"oe_up_{idx}",
                                     disabled=(idx == 0),
                                     help="Move slide up"):
                    slides[idx], slides[idx - 1] = slides[idx - 1], slides[idx]
                    rd["slides"] = slides
                    st.session_state.research_data = rd
                    st.rerun()
                # Move down
                if btn_row[1].button("↓", key=f"oe_dn_{idx}",
                                     disabled=(idx == total - 1),
                                     help="Move slide down"):
                    slides[idx], slides[idx + 1] = slides[idx + 1], slides[idx]
                    rd["slides"] = slides
                    st.session_state.research_data = rd
                    st.rerun()
                # Delete
                if btn_row[2].button("✕", key=f"oe_del_{idx}",
                                     disabled=(total <= 2),
                                     help="Remove slide"):
                    to_delete.append(idx)

            # Bullet points — one text_area, newline-separated
            bullets_raw = "\n".join(slide.get("bullet_points", []))
            new_bullets  = st.text_area(
                "Bullet points (one per line)",
                value=bullets_raw,
                height=110,
                key=f"oe_bp_{idx}",
                help="Edit or add bullet points. Each line becomes one bullet.",
            )
            slides[idx]["bullet_points"] = [
                b.strip() for b in new_bullets.split("\n") if b.strip()
            ] or ["Key point"]

            # Speaker notes (collapsible inner area)
            slides[idx]["speaker_notes"] = st.text_area(
                "Speaker notes (optional)",
                value=slide.get("speaker_notes", ""),
                height=70,
                key=f"oe_sn_{idx}",
            )

    # Apply deletions (reverse order to preserve indices)
    for idx in sorted(to_delete, reverse=True):
        slides.pop(idx)
    rd["slides"] = slides
    st.session_state.research_data = rd

    # Add slide button
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("➕  Add blank slide", key="oe_add"):
        slides.append({
            "title": f"New Slide {len(slides) + 1}",
            "bullet_points": ["Add your key point here"],
            "speaker_notes": "",
        })
        rd["slides"] = slides
        st.session_state.research_data = rd
        st.rerun()

    st.markdown("---")

    # Key stats editor
    with st.expander("📊 Key statistics (used in stats slide)", expanded=False):
        stats_raw = "\n".join(rd.get("key_stats", []))
        new_stats  = st.text_area(
            "One stat per line",
            value=stats_raw,
            height=120,
            key="oe_stats",
        )
        rd["key_stats"] = [s.strip() for s in new_stats.split("\n") if s.strip()]
        st.session_state.research_data = rd

    st.markdown("<br>", unsafe_allow_html=True)
    ca, cb, cc = st.columns([1, 2, 1])
    with cb:
        if st.button("⚡  Looks good — Build Presentation",
                     use_container_width=True, type="primary", key="oe_confirm"):
            st.session_state.outline_confirmed = True
            st.rerun()

    with cc:
        if st.button("🔄 Re-research from scratch", use_container_width=True,
                     key="oe_restart"):
            st.session_state.outline_ready     = False
            st.session_state.outline_confirmed = False
            st.session_state.research_data     = None
            st.rerun()


# ═══════════════════════════════════════════
# PPT MODE
# ═══════════════════════════════════════════
if mode == "ppt":
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown('<div class="section-header">Describe your presentation</div>', unsafe_allow_html=True)

        # Example prompts — clicking one pre-fills AND auto-generates
        picked = render_example_prompts(EXAMPLE_PROMPTS_PPT, key_prefix="ppt_ex")
        if picked:
            st.session_state.ppt_topic = picked
            st.session_state.example_trigger_ppt = True
            st.rerun()

        topic = st.text_area(
            "Topic",
            value=st.session_state.ppt_topic,
            placeholder="e.g., 'The future of renewable energy in Gujarat by 2035'",
            height=100,
            label_visibility="collapsed",
            key="ppt_topic_input",
        )
        # Sync back so example pills work
        st.session_state.ppt_topic = topic

        ca, cb = st.columns(2)
        with ca:
            audience = st.selectbox("Target audience", AUDIENCE_PRESETS)
            if audience == "Custom":
                audience = st.text_input("Specify your audience")
        with cb:
            sc_label   = st.selectbox("Slide count", list(SLIDE_COUNT_OPTIONS.keys()))
            slide_count = SLIDE_COUNT_OPTIONS[sc_label]

        # NEW: Tone + Language on same row
        ct, cl = st.columns(2)
        with ct:
            tone = render_tone_selector(key="ppt_tone")
        with cl:
            language = render_language_selector(key="ppt_lang")

        additional = st.text_input(
            "Additional instructions (optional)",
            placeholder="e.g., 'Focus on Ahmedabad, include case studies, add data from 2023'",
        )

    with col2:
        selected_theme = render_theme_picker()
        render_theme_preview(selected_theme)

    st.markdown("<br>", unsafe_allow_html=True)
    _, bc, _ = st.columns([1, 2, 1])
    with bc:
        gen = st.button("⚡  Generate Presentation", use_container_width=True,
                        type="primary", key="gen_ppt")

    # ── Handle demo trigger ───────────────────────────────────────────────
    if st.session_state.get("demo_trigger_ppt"):
        st.session_state.demo_trigger_ppt = False
        audience      = st.session_state.demo_audience
        slide_count   = st.session_state.demo_slide_count
        tone          = st.session_state.demo_tone
        language      = st.session_state.demo_language
        selected_theme = st.session_state.demo_theme
        topic         = st.session_state.ppt_topic
        additional    = ""
        gen           = True
    elif st.session_state.get("example_trigger_ppt"):
        st.session_state.example_trigger_ppt = False
        topic         = st.session_state.ppt_topic
        gen           = True
    else:
        gen = st.button("⚡  Generate Presentation", use_container_width=True,
                        type="primary", key="gen_ppt_hidden") if False else gen

    # ── PHASE A: Research → show outline editor ──────────────────────────────
    if gen and topic:
        if len(topic.strip()) < 5:
            st.warning("Enter a more descriptive topic.")
            st.stop()
        if not GEMINI_API_KEY and not CLAUDE_API_KEY:
            st.error("Add at least one API key to .env")
            st.stop()

        pp, sp = st.empty(), st.empty()

        with pp.container():
            render_live_ticker(
                step_label="Step 1 of 4 — Research",
                message=f"Asking Claude to research '{topic[:50]}…' in {language.split()[0]} · {tone} tone",
                steps=[
                    {"label": "Research",      "status": "active"},
                    {"label": "Edit outline",  "status": "pending"},
                    {"label": "Build slides",  "status": "pending"},
                    {"label": "Ready",         "status": "pending"},
                ],
                duration_s=25,
            )
        try:
            with st.spinner(""):
                rd = research_topic_for_ppt(
                    topic=topic, audience=audience, slide_count=slide_count,
                    additional_instructions=additional, tone=tone, language=language,
                )
                st.session_state.research_data     = rd
                st.session_state.outline_ready     = True
                st.session_state.outline_confirmed = False
                st.session_state.outline_topic     = topic
                st.session_state.outline_theme     = selected_theme
                st.session_state.outline_audience  = audience
                st.session_state.outline_language  = language
                st.session_state.outline_tone      = tone
                st.session_state.outline_additional = additional
                st.session_state.outline_slide_images = None
        except Exception as e:
            pp.empty()
            render_error_card(str(e), retry_key="ppt_retry_a")
            st.stop()

        pp.empty(); sp.empty()
        st.rerun()

    # ── PHASE B: Outline editor ───────────────────────────────────────────
    if st.session_state.outline_ready and not st.session_state.outline_confirmed:
        rd = st.session_state.research_data
        _render_outline_editor(rd)
        st.stop()

    # ── PHASE C: Build slides after confirmation ──────────────────────────
    if st.session_state.outline_confirmed:
        rd             = st.session_state.research_data
        selected_theme = st.session_state.outline_theme
        topic          = st.session_state.outline_topic
        language       = st.session_state.outline_language
        tone           = st.session_state.outline_tone
        lang_short     = language.split(" ")[0]

        pp, sp, rp = st.empty(), st.empty(), st.empty()
        t0 = time.time()

        sn  = len(rd.get("slides", []))
        eng = rd.get("_engine", "gemini").capitalize()

        # Step 2: Images
        with pp.container():
            render_live_ticker(
                step_label="Step 2 of 4 — Fetching Images",
                message=f"Generating {sn} topic-locked images via Pollinations AI…",
                steps=[
                    {"label": "Research done",   "status": "done"},
                    {"label": "Outline ✓",        "status": "done"},
                    {"label": "Fetching images",  "status": "active"},
                    {"label": "Building slides",  "status": "pending"},
                    {"label": "Ready",            "status": "pending"},
                ],
                duration_s=sn * 4,
            )
        image_error_msg = None
        try:
            with st.spinner(""):
                ip     = generate_slide_image_prompts(rd.get("slides", []), topic=topic)
                si     = generate_slide_images(ip)
                img_ok = sum(1 for x in si if x)
        except Exception as e:
            si = [None] * len(rd.get("slides", []))
            img_ok = 0
            image_error_msg = f"{type(e).__name__}: {str(e)[:200]}"

        # Step 3: Build PPTX
        with pp.container():
            render_live_ticker(
                step_label="Step 3 of 4 — Building Slides",
                message=f"Assembling {sn} slides with {selected_theme} theme · {img_ok} images embedded…",
                steps=[
                    {"label": "Research done",   "status": "done"},
                    {"label": "Outline ✓",        "status": "done"},
                    {"label": f"{img_ok} images", "status": "done"},
                    {"label": "Building slides",  "status": "active"},
                    {"label": "Ready",            "status": "pending"},
                ],
                duration_s=12,
            )
        try:
            with st.spinner(""):
                fb, method = generate_presentation(rd, selected_theme, si)
                st.session_state.generated_file = fb
        except Exception as e:
            pp.empty()
            render_error_card(str(e), retry_key="ppt_retry_c")
            st.stop()

        # Step 4: Live Preview
        with pp.container():
            render_live_ticker(
                step_label="Step 4 of 4 — Rendering Preview",
                message="Converting slides to thumbnails for in-app preview…",
                steps=[
                    {"label": "Research done",   "status": "done"},
                    {"label": "Outline ✓",        "status": "done"},
                    {"label": f"{img_ok} images", "status": "done"},
                    {"label": "Slides built",     "status": "done"},
                    {"label": "Rendering…",       "status": "active"},
                ],
                duration_s=10,
            )
        try:
            with st.spinner(""):
                thumbnails = make_thumbnails(fb, max_slides=8)
                st.session_state.slide_thumbnails = thumbnails
        except Exception:
            thumbnails = []
            st.session_state.slide_thumbnails = []

        dur = _fmt_dur(time.time() - t0)
        with pp.container():
            render_live_ticker(
                step_label="Complete!",
                message=f"Your presentation is ready — {sn} slides in {dur}",
                steps=[
                    {"label": "Research done",   "status": "done"},
                    {"label": "Outline ✓",        "status": "done"},
                    {"label": f"{img_ok} images", "status": "done"},
                    {"label": "Slides built",     "status": "done"},
                    {"label": "Ready! ✓",         "status": "done"},
                ],
                duration_s=1,
            )

        # Reset editor state so re-runs don't loop
        st.session_state.outline_ready     = False
        st.session_state.outline_confirmed = False

        with rp.container():
            render_result_banner(
                "Presentation ready!",
                f"{sn} slides · {eng} · {img_ok} images · {selected_theme} · {lang_short} · {dur}"
            )

            # Generation stats card
            render_gen_stats(
                duration=dur, engine=eng, slide_count=sn,
                img_count=img_ok, language=lang_short, tone=tone,
            )

            # LIVE SLIDE PREVIEW
            render_slide_previews(thumbnails, rd.get("slides", []))

            # Collapsible research outline
            with st.expander("📋 Research outline", expanded=False):
                st.markdown(f"**{rd.get('title','')}**")
                st.caption(rd.get("subtitle", ""))
                for i, sl in enumerate(rd.get("slides", []), 1):
                    st.markdown(f"**Slide {i}:** {sl.get('title', '')}")
                    for bp in sl.get("bullet_points", []):
                        st.markdown(f"  - {bp}")

            stats = rd.get("key_stats", [])
            if stats:
                with st.expander("📊 Key statistics", expanded=False):
                    for s in stats:
                        st.markdown(f"• {s}")

            # Image generation debug info (shows what happened per slide)
            debug_info = get_image_debug_info()
            if debug_info or image_error_msg:
                with st.expander(f"🖼️ Image generation log ({img_ok}/{sn} images)", expanded=(img_ok == 0)):
                    if image_error_msg:
                        st.error(f"Pipeline error: {image_error_msg}")
                    if debug_info:
                        for line in debug_info:
                            if "OK" in line:
                                st.success(line)
                            elif "ALL FAILED" in line:
                                st.error(line)
                            else:
                                st.warning(line)
                    st.caption("If all slides show 'ALL FAILED', your network may be blocking Pollinations.ai or Picsum. Try switching networks (mobile hotspot).")

            # Download button
            st.download_button(
                "⬇️  Download .pptx",
                data=fb,
                file_name=_safe_filename(topic, "pptx"),
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                use_container_width=True,
            )

            st.session_state.history.append({
                "type": "ppt", "topic": topic,
                "time": time.strftime("%I:%M %p"),
                "duration": dur, "engine": eng,
                "language": lang_short,
                "tone": tone,
            })

    elif gen and not topic:
        st.warning("Please enter a topic.")


# ═══════════════════════════════════════════
# EXCEL MODE
# ═══════════════════════════════════════════
elif mode == "excel":
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown('<div class="section-header">Describe your spreadsheet</div>', unsafe_allow_html=True)

        # Example prompts — clicking one pre-fills AND auto-generates
        picked_xl = render_example_prompts(EXAMPLE_PROMPTS_EXCEL, key_prefix="xl_ex")
        if picked_xl:
            st.session_state.excel_topic = picked_xl
            st.session_state.example_trigger_xl = True
            st.rerun()

        topic = st.text_area(
            "Topic",
            value=st.session_state.excel_topic,
            placeholder="e.g., 'E-commerce revenue breakdown for a DTC fashion brand, Q1-Q4 2024'",
            height=100,
            label_visibility="collapsed",
            key="excel_topic_input",
        )
        st.session_state.excel_topic = topic

        ca, cb = st.columns(2)
        with ca:
            output_type = st.selectbox("Output type", EXCEL_OUTPUT_TYPES)
        with cb:
            excel_theme = st.selectbox("Color theme", list(EXCEL_THEMES.keys()))

        additional = st.text_input(
            "Additional instructions (optional)",
            placeholder="e.g., 'Include monthly breakdown, compare 3 competitors'",
            key="excel_add",
        )

    with col2:
        st.markdown('<div class="section-header">Theme preview</div>', unsafe_allow_html=True)
        render_excel_theme_preview(excel_theme, EXCEL_THEMES[excel_theme])

    st.markdown("<br>", unsafe_allow_html=True)
    _, bc, _ = st.columns([1, 2, 1])
    with bc:
        gen_x = st.button("📊  Generate Excel Sheet", use_container_width=True,
                          type="primary", key="gen_xl")

    # Handle demo trigger for Excel
    if st.session_state.get("demo_trigger_xl"):
        st.session_state.demo_trigger_xl = False
        topic       = st.session_state.excel_topic
        output_type = st.session_state.demo_output_type
        excel_theme = st.session_state.demo_excel_theme
        additional  = ""
        gen_x       = True
    elif st.session_state.get("example_trigger_xl"):
        st.session_state.example_trigger_xl = False
        topic       = st.session_state.excel_topic
        gen_x       = True

    if gen_x and topic:
        if len(topic.strip()) < 5:
            st.warning("Enter a more descriptive topic.")
            st.stop()
        if not GEMINI_API_KEY and not CLAUDE_API_KEY:
            st.error("Add at least one API key to .env")
            st.stop()

        pp, sp, rp = st.empty(), st.empty(), st.empty()
        t0 = time.time()

        with pp.container():
            render_live_ticker(
                step_label="Step 1 of 2 — Generating Data",
                message=f"Asking {('Claude' if CLAUDE_API_KEY else 'Gemini')} to create {output_type.lower()} data for '{topic[:45]}…'",
                steps=[
                    {"label": "Generating data", "status": "active"},
                    {"label": "Building Excel",  "status": "pending"},
                    {"label": "Ready",           "status": "pending"},
                ],
                duration_s=20,
            )
        try:
            with st.spinner(""):
                rd = research_topic_for_excel(
                    topic=topic, output_type=output_type,
                    additional_instructions=additional,
                )
                st.session_state.research_data = rd
        except Exception as e:
            pp.empty()
            render_error_card(str(e), retry_key="xl_retry")
            st.stop()

        eng = rd.get("_engine", "gemini").capitalize()
        sn  = len(rd.get("sheets", []))

        with pp.container():
            render_live_ticker(
                step_label="Step 2 of 2 — Building Excel",
                message=f"Creating {sn} sheet(s) with {excel_theme} theme, charts & conditional formatting…",
                steps=[
                    {"label": f"{eng} data done", "status": "done"},
                    {"label": "Building Excel",   "status": "active"},
                    {"label": "Ready",            "status": "pending"},
                ],
                duration_s=8,
            )
        try:
            with st.spinner(""):
                fb = generate_excel(rd, excel_theme)
                st.session_state.generated_file = fb
        except Exception as e:
            pp.empty()
            render_error_card(str(e), retry_key="xl_retry_2")
            st.stop()

        dur = _fmt_dur(time.time() - t0)
        with pp.container():
            render_live_ticker(
                step_label="Complete!",
                message=f"Excel file ready — {sn} sheet(s) built in {dur}",
                steps=[
                    {"label": f"{eng} data done", "status": "done"},
                    {"label": "Excel built",      "status": "done"},
                    {"label": "Ready! ✓",         "status": "done"},
                ],
                duration_s=1,
            )

        with rp.container():
            render_result_banner(
                "Excel file ready!",
                f"{sn} sheet(s) · {eng} research · {excel_theme} · {dur}",
            )

            # Stats card
            render_gen_stats(
                duration=dur, engine=eng, slide_count=sn,
                img_count=0, language="English", tone="Data",
            )

            with st.expander("📋 Data preview", expanded=True):
                import pandas as pd
                for sh in rd.get("sheets", []):
                    st.markdown(f"**{sh.get('name', 'Sheet')}**")
                    h_, d_ = sh.get("headers", []), sh.get("data", [])
                    if h_ and d_:
                        try:
                            nc_ = len(h_)
                            cr_ = [list(r)[:nc_] + [""] * (nc_ - len(r)) if len(r) < nc_
                                   else list(r)[:nc_] for r in d_ if isinstance(r, (list, tuple))]
                            st.dataframe(pd.DataFrame(cr_, columns=h_), use_container_width=True)
                        except Exception:
                            st.info("Preview unavailable — data is in the downloaded file.")

            summary = rd.get("summary", "")
            if summary:
                with st.expander("💡 Key takeaways", expanded=False):
                    st.markdown(summary)

            st.download_button(
                "⬇️  Download .xlsx",
                data=fb,
                file_name=_safe_filename(topic, "xlsx"),
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
            st.session_state.history.append({
                "type": "excel", "topic": topic,
                "time": time.strftime("%I:%M %p"),
                "duration": dur, "engine": eng,
            })

    elif gen_x and not topic:
        st.warning("Please enter a topic.")


# ═══════════════════════════════════════════
# HELP & FOOTER
# ═══════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
with st.expander("❓ Help & FAQ", expanded=False):
    render_help_section()

render_footer(GEMINI_MODEL)