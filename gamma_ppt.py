"""
gamma_ppt.py — DeckForge AI v7.0 — Multi-Layout Presentation Generator
8 distinct slide layouts:
  title, content, two_column, stats, timeline, quote, chart_placeholder, closing
Pexels API for real stock photos + Pollinations + Picsum fallback.
Layout dispatcher: AI tells each slide what layout to use.
"""

import io
import requests
import urllib.parse
import time
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from config import PPT_THEMES, PEXELS_API_KEY


# ═══════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════

def _hex(h):
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def _shape(slide, stype, x, y, w, h, fill=None, line=None):
    s = slide.shapes.add_shape(stype, x, y, w, h)
    s.line.fill.background()
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = _hex(fill)
    if line:
        s.line.color.rgb = _hex(line)
        s.line.width = Pt(1)
    return s

def _text(slide, txt, x, y, w, h, sz=14, font="Calibri", color="#1E293B",
          bold=False, italic=False, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = str(txt)
    r.font.size = Pt(sz)
    r.font.name = font
    r.font.color.rgb = _hex(color)
    r.font.bold = bold
    r.font.italic = italic
    return tb

def _bullets(slide, items, x, y, w, h, sz=14, color="#334155", accent="#6366F1", font="Calibri"):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(6)
        br = p.add_run()
        br.text = "● "
        br.font.size = Pt(8)
        br.font.color.rgb = _hex(accent)
        br.font.name = font
        tr = p.add_run()
        tr.text = str(item)
        tr.font.size = Pt(sz)
        tr.font.color.rgb = _hex(color)
        tr.font.name = font
    return tb

def _add_image(slide, img_bytes, x, y, w, h):
    if not img_bytes:
        return False
    try:
        slide.shapes.add_picture(io.BytesIO(img_bytes), x, y, w, h)
        return True
    except Exception:
        return False

def _bg(slide, color):
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = _hex(color)


# ═══════════════════════════════════════════════
# IMAGE FETCHING — Pexels + Pollinations + Picsum
# ═══════════════════════════════════════════════

_last_image_debug = []

def get_image_debug_info():
    return list(_last_image_debug)

def _pexels(query, w=800, h=600):
    if not PEXELS_API_KEY:
        return (None, "pexels: no key")
    try:
        r = requests.get(
            f"https://api.pexels.com/v1/search?query={urllib.parse.quote(query)}&per_page=3&orientation=landscape",
            headers={"Authorization": PEXELS_API_KEY}, timeout=10,
        )
        if r.status_code != 200:
            return (None, f"pexels HTTP {r.status_code}")
        photos = r.json().get("photos", [])
        if not photos:
            return (None, f"pexels: 0 results for '{query[:25]}'")
        url = photos[0].get("src", {}).get("large", "")
        if not url:
            return (None, "pexels: no URL")
        ir = requests.get(url, timeout=15)
        if ir.status_code == 200 and len(ir.content) > 1000:
            return (ir.content, f"pexels OK ({len(ir.content)//1024}KB)")
        return (None, f"pexels img HTTP {ir.status_code}")
    except Exception as e:
        return (None, f"pexels: {type(e).__name__}")

def _pollinations(query, seed=42):
    try:
        q = query[:60]
        r = requests.get(
            f"https://image.pollinations.ai/prompt/{urllib.parse.quote(q)}?width=800&height=600&nologo=true&seed={seed}",
            headers={"User-Agent": "DeckForgeAI/7"}, timeout=30, allow_redirects=True,
        )
        if r.status_code == 200 and len(r.content) > 1000 and r.content[:3] in (b'\xff\xd8\xff', b'\x89PN'):
            return (r.content, f"pollinations OK ({len(r.content)//1024}KB)")
        return (None, f"pollinations HTTP {r.status_code}")
    except Exception as e:
        return (None, f"pollinations: {type(e).__name__}")

def _picsum(seed=42):
    try:
        r = requests.get(f"https://picsum.photos/seed/df{seed}/800/600", timeout=12, allow_redirects=True)
        if r.status_code == 200 and len(r.content) > 1000:
            return (r.content, f"picsum OK ({len(r.content)//1024}KB)")
        return (None, f"picsum HTTP {r.status_code}")
    except Exception as e:
        return (None, f"picsum: {type(e).__name__}")

def _fetch_one(args):
    idx, query = args
    seed = 100 + idx * 13
    for fn, a in [(_pexels, (query,)), (_pexels, (" ".join(query.split()[:3]),)),
                  (_pollinations, (query, seed)), (_picsum, (seed,))]:
        img, st = fn(*a)
        if img:
            _last_image_debug.append(f"Slide {idx+1}: {st}")
            return img
    _last_image_debug.append(f"Slide {idx+1}: ALL FAILED")
    return None

def generate_slide_images(prompts):
    from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError
    global _last_image_debug
    _last_image_debug = []
    results = [None] * len(prompts)
    with ThreadPoolExecutor(max_workers=4) as ex:
        fs = {ex.submit(_fetch_one, (i, p)): i for i, p in enumerate(prompts)}
        try:
            for f in as_completed(fs, timeout=120):
                results[fs[f]] = f.result(timeout=5)
        except (TimeoutError, Exception):
            _last_image_debug.append("TIMEOUT")
    return results


# ═══════════════════════════════════════════════
# SLIDE LAYOUT BUILDERS
# ═══════════════════════════════════════════════

def _build_title(prs, sd, th, imgs):
    """Full-impact title slide — dark bg, accent bar, optional image."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(s, th.get("bg", "#0F0F23"))
    is_dark = th["bg"].startswith("#0") or th["bg"].startswith("#1")
    tc = th["text"] if is_dark else th.get("secondary", "#1E293B")

    # Left accent
    _shape(s, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.1), Inches(7.5), fill=th["primary"])

    # Image on right
    si = sd.get("slide_number", 1) - 1
    img = imgs.get(si) if isinstance(imgs, dict) else (imgs[si] if si < len(imgs) else None)
    has_img = _add_image(s, img, Inches(7.5), Inches(0.8), Inches(5.3), Inches(5.5))

    # Title
    _text(s, sd.get("title", "Untitled"), Inches(0.8), Inches(1.8),
          Inches(6.5 if has_img else 10), Inches(2), sz=44, font="Georgia", bold=True, color=tc)

    # Subtitle
    sub = sd.get("subtitle", "")
    if sub:
        _text(s, sub, Inches(0.8), Inches(3.8), Inches(6.5), Inches(0.8), sz=18, color=th["primary"])

    # Bottom accent
    _shape(s, MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.1), Inches(13.333), Inches(0.4), fill=th["primary"])
    _text(s, "Generated by DeckForge AI", Inches(0.8), Inches(6.5), Inches(4), Inches(0.4),
          sz=9, italic=True, color="#666688")


def _build_content(prs, sd, th, imgs):
    """Standard content slide — bullets + optional image on right."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    is_dark = th["bg"].startswith("#0") or th["bg"].startswith("#1")
    _bg(s, th["bg"])
    tc = th["text"]
    mc = "#94A3B8" if is_dark else "#64748B"

    # Top accent bar
    _shape(s, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Pt(4), fill=th["primary"])

    # Title
    _text(s, sd.get("title", ""), Inches(0.8), Inches(0.5), Inches(10), Inches(0.7),
          sz=28, font="Georgia", bold=True, color=tc)

    # Image
    si = sd.get("slide_number", 1) - 1
    img = imgs.get(si) if isinstance(imgs, dict) else (imgs[si] if si < len(imgs) else None)
    has_img = _add_image(s, img, Inches(8.5), Inches(1.5), Inches(4.3), Inches(4.5))
    bw = 7.0 if has_img else 11.5

    # Bullets
    bullets = sd.get("bullet_points", sd.get("bullets", []))
    if bullets:
        _bullets(s, bullets, Inches(0.8), Inches(1.5), Inches(bw), Inches(5),
                 sz=15, color=tc, accent=th["primary"])

    # Slide number
    _text(s, str(sd.get("slide_number", "")), Inches(12.5), Inches(6.9), Inches(0.6), Inches(0.4),
          sz=10, color=mc, align=PP_ALIGN.RIGHT)


def _build_two_column(prs, sd, th, imgs):
    """Two-column comparison layout with card backgrounds."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(s, th["bg"])
    is_dark = th["bg"].startswith("#0") or th["bg"].startswith("#1")
    tc = th["text"]
    card_bg = "#1E293B" if is_dark else "#FFFFFF"

    _shape(s, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Pt(4), fill=th["primary"])
    _text(s, sd.get("title", ""), Inches(0.8), Inches(0.5), Inches(10), Inches(0.7),
          sz=28, font="Georgia", bold=True, color=tc)

    # Left card
    _shape(s, MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.6), Inches(5.8), Inches(5.2), fill=card_bg)
    _shape(s, MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.6), Pt(5), Inches(5.2), fill=th["primary"])
    _text(s, sd.get("left_title", "Option A"), Inches(0.9), Inches(1.8), Inches(5), Inches(0.5),
          sz=18, bold=True, color=th["primary"])
    left_b = sd.get("left_bullets", sd.get("bullet_points", [])[:3])
    if left_b:
        _bullets(s, left_b, Inches(0.9), Inches(2.5), Inches(5), Inches(3.8),
                 sz=13, color=tc, accent=th["primary"])

    # Right card
    accent2 = sd.get("accent_alt", th.get("accent", "#EC4899"))
    _shape(s, MSO_SHAPE.RECTANGLE, Inches(7.0), Inches(1.6), Inches(5.8), Inches(5.2), fill=card_bg)
    _shape(s, MSO_SHAPE.RECTANGLE, Inches(7.0), Inches(1.6), Pt(5), Inches(5.2), fill=accent2)
    _text(s, sd.get("right_title", "Option B"), Inches(7.4), Inches(1.8), Inches(5), Inches(0.5),
          sz=18, bold=True, color=accent2)
    right_b = sd.get("right_bullets", sd.get("bullet_points", [])[3:6])
    if right_b:
        _bullets(s, right_b, Inches(7.4), Inches(2.5), Inches(5), Inches(3.8),
                 sz=13, color=tc, accent=accent2)


def _build_stats(prs, sd, th, imgs):
    """Big number stats slide with metric cards."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    is_dark = th["bg"].startswith("#0") or th["bg"].startswith("#1")
    _bg(s, th["bg"] if not is_dark else "#0F172A")
    tc = "#FFFFFF" if not is_dark else th["text"]

    _text(s, sd.get("title", "Key Metrics"), Inches(0.8), Inches(0.5), Inches(10), Inches(0.7),
          sz=28, font="Georgia", bold=True, color=tc)
    _shape(s, MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.2), Inches(0.8), Pt(3), fill=th["primary"])

    stats = sd.get("stats", [])
    if not stats:
        # Try to extract from bullet_points
        for bp in sd.get("bullet_points", [])[:4]:
            parts = str(bp).split(":")
            if len(parts) >= 2:
                stats.append({"value": parts[0].strip(), "label": parts[1].strip()})
            else:
                stats.append({"value": bp[:15], "label": bp[15:]})

    n = min(len(stats), 4)
    if n == 0:
        return
    cw = (11.7 - (n - 1) * 0.3) / n

    for i, st in enumerate(stats[:4]):
        x = 0.8 + i * (cw + 0.3)
        _shape(s, MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.8), Inches(cw), Inches(4.5),
               fill="#1E293B" if not is_dark else "#111827")
        _shape(s, MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.8), Inches(cw), Pt(4), fill=th["primary"])
        val = st.get("value", st) if isinstance(st, dict) else str(st)[:20]
        lab = st.get("label", "") if isinstance(st, dict) else str(st)[20:]
        chg = st.get("change", "") if isinstance(st, dict) else ""
        _text(s, val, Inches(x + 0.2), Inches(2.5), Inches(cw - 0.4), Inches(1),
              sz=36, bold=True, color=th["primary"], align=PP_ALIGN.CENTER)
        _text(s, lab, Inches(x + 0.2), Inches(3.7), Inches(cw - 0.4), Inches(0.5),
              sz=13, color="#94A3B8", align=PP_ALIGN.CENTER)
        if chg:
            cc = "#10B981" if str(chg).startswith("+") else "#EF4444"
            _text(s, chg, Inches(x + 0.2), Inches(4.5), Inches(cw - 0.4), Inches(0.4),
                  sz=16, bold=True, color=cc, align=PP_ALIGN.CENTER)


def _build_timeline(prs, sd, th, imgs):
    """Timeline / roadmap slide with horizontal flow."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(s, th["bg"])
    tc = th["text"]

    _shape(s, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Pt(4), fill=th["primary"])
    _text(s, sd.get("title", "Timeline"), Inches(0.8), Inches(0.5), Inches(10), Inches(0.7),
          sz=28, font="Georgia", bold=True, color=tc)

    milestones = sd.get("milestones", [])
    if not milestones:
        for bp in sd.get("bullet_points", [])[:5]:
            milestones.append({"title": bp, "date": "", "desc": ""})

    n = min(len(milestones), 5)
    if n == 0:
        return

    # Horizontal line
    ly = 3.5
    _shape(s, MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(ly), Inches(11.7), Pt(3), fill=th["primary"])
    sw = 11.7 / n

    for i, ms in enumerate(milestones[:5]):
        x = 0.8 + i * sw + sw / 2 - 0.15
        _shape(s, MSO_SHAPE.OVAL, Inches(x), Inches(ly - 0.15), Inches(0.35), Inches(0.35),
               fill=th["primary"])
        date = ms.get("date", "") if isinstance(ms, dict) else ""
        title = ms.get("title", str(ms)) if isinstance(ms, dict) else str(ms)
        desc = ms.get("desc", ms.get("description", "")) if isinstance(ms, dict) else ""
        _text(s, date, Inches(0.8 + i * sw), Inches(ly - 1.1), Inches(sw), Inches(0.5),
              sz=12, bold=True, color=th["primary"], align=PP_ALIGN.CENTER)
        _text(s, title, Inches(0.8 + i * sw), Inches(ly + 0.5), Inches(sw), Inches(0.5),
              sz=13, bold=True, color=tc, align=PP_ALIGN.CENTER)
        _text(s, desc, Inches(0.8 + i * sw), Inches(ly + 1.0), Inches(sw), Inches(0.8),
              sz=10, color="#64748B", align=PP_ALIGN.CENTER)


def _build_quote(prs, sd, th, imgs):
    """Quote / testimonial slide with big quote marks."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    is_dark = th["bg"].startswith("#0") or th["bg"].startswith("#1")
    _bg(s, th["bg"] if not is_dark else "#0F172A")
    tc = "#FFFFFF" if not is_dark else th["text"]

    _text(s, "\u201C", Inches(0.8), Inches(1.0), Inches(2), Inches(2),
          sz=120, color=th["primary"], font="Georgia")
    quote = sd.get("quote", sd.get("title", ""))
    _text(s, quote, Inches(1.5), Inches(2.5), Inches(10), Inches(2.5),
          sz=24, italic=True, color=tc, font="Georgia")
    attr = sd.get("attribution", sd.get("subtitle", ""))
    if attr:
        _text(s, f"— {attr}", Inches(1.5), Inches(5.2), Inches(10), Inches(0.5),
              sz=14, color=th["primary"])


def _build_chart_placeholder(prs, sd, th, imgs):
    """Chart slide — shows data as visual card layout (no Plotly dependency)."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(s, th["bg"])
    tc = th["text"]

    _shape(s, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Pt(4), fill=th["primary"])
    _text(s, sd.get("title", "Data"), Inches(0.8), Inches(0.5), Inches(10), Inches(0.7),
          sz=28, font="Georgia", bold=True, color=tc)

    # Show bullet points as data cards
    bullets = sd.get("bullet_points", [])
    for i, bp in enumerate(bullets[:6]):
        col = i % 3
        row = i // 3
        x = 0.8 + col * 4.1
        y = 1.8 + row * 2.6
        is_dark = th["bg"].startswith("#0") or th["bg"].startswith("#1")
        _shape(s, MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(3.8), Inches(2.2),
               fill="#1E293B" if is_dark else "#FFFFFF")
        _shape(s, MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(3.8), Pt(4), fill=th["primary"])
        _text(s, bp, Inches(x + 0.3), Inches(y + 0.4), Inches(3.2), Inches(1.5),
              sz=13, color=tc)


def _build_closing(prs, sd, th, imgs):
    """Closing / thank you slide."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    is_dark = th["bg"].startswith("#0") or th["bg"].startswith("#1")
    _bg(s, th["bg"] if not is_dark else "#0F172A")
    tc = "#FFFFFF" if not is_dark else th["text"]

    _shape(s, MSO_SHAPE.RECTANGLE, Inches(5.5), Inches(1.5), Inches(2), Pt(4), fill=th["primary"])
    _text(s, sd.get("title", "Thank You"), Inches(1), Inches(2.0), Inches(11.3), Inches(1.2),
          sz=44, font="Georgia", bold=True, color=tc, align=PP_ALIGN.CENTER)

    sub = sd.get("subtitle", "")
    if sub:
        _text(s, sub, Inches(1), Inches(3.5), Inches(11.3), Inches(0.6),
              sz=20, color=th["primary"], align=PP_ALIGN.CENTER)

    contact = sd.get("contact", "")
    if contact:
        _text(s, contact, Inches(1), Inches(4.5), Inches(11.3), Inches(0.5),
              sz=14, color="#94A3B8", align=PP_ALIGN.CENTER)

    bullets = sd.get("bullet_points", [])
    for j, bp in enumerate(bullets[:3]):
        _text(s, bp, Inches(2.5), Inches(5.0 + j * 0.5), Inches(8.3), Inches(0.45),
              sz=14, color="#94A3B8", align=PP_ALIGN.CENTER)

    _shape(s, MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.1), Inches(13.333), Inches(0.4), fill=th["primary"])
    _text(s, "Generated by DeckForge AI ⚡", Inches(4), Inches(6.5), Inches(5.3), Inches(0.4),
          sz=9, italic=True, color="#666688", align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════
# LAYOUT DISPATCHER
# ═══════════════════════════════════════════════

_BUILDERS = {
    "title": _build_title,
    "content": _build_content,
    "two_column": _build_two_column,
    "comparison": _build_two_column,
    "stats": _build_stats,
    "metrics": _build_stats,
    "timeline": _build_timeline,
    "process": _build_timeline,
    "roadmap": _build_timeline,
    "quote": _build_quote,
    "testimonial": _build_quote,
    "chart": _build_chart_placeholder,
    "data": _build_chart_placeholder,
    "image_focus": _build_content,
    "closing": _build_closing,
}


# ═══════════════════════════════════════════════
# MAIN GENERATOR
# ═══════════════════════════════════════════════

def generate_pptx_fallback(research_data, theme_name="Midnight Ember", slide_images=None):
    """Generate a complete PPTX using layout dispatcher."""
    theme = PPT_THEMES.get(theme_name, list(PPT_THEMES.values())[0])
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slides = research_data.get("slides", [])
    imgs = slide_images or [None] * len(slides)
    while len(imgs) < len(slides):
        imgs.append(None)

    for i, sd in enumerate(slides):
        sd["slide_number"] = i + 1
        layout = sd.get("layout", "content").lower().strip()

        # Auto-assign layout if not specified
        if i == 0:
            layout = "title"
        elif i == len(slides) - 1:
            layout = "closing"

        builder = _BUILDERS.get(layout, _build_content)
        try:
            builder(prs, sd, theme, imgs)
        except Exception as e:
            # Fallback to basic content slide
            s = prs.slides.add_slide(prs.slide_layouts[6])
            _bg(s, theme["bg"])
            _text(s, sd.get("title", f"Slide {i+1}"), Inches(0.8), Inches(2),
                  Inches(10), Inches(1.5), sz=32, font="Georgia", bold=True, color=theme["text"])

    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.getvalue()


def generate_presentation(research_data, theme_name="Midnight Ember", slide_images=None):
    """Main entry point. Returns (bytes, method_string)."""
    result = generate_pptx_fallback(research_data, theme_name, slide_images)
    return result, "deckforge"


# ═══════════════════════════════════════════════
# SLIDE PREVIEW (optional — needs LibreOffice)
# ═══════════════════════════════════════════════

def render_slide_previews(pptx_bytes, max_slides=8):
    """Convert .pptx to PNG thumbnails. Returns [] if unavailable."""
    import tempfile, subprocess, os, glob
    try:
        with tempfile.TemporaryDirectory() as td:
            pptx_path = os.path.join(td, "deck.pptx")
            with open(pptx_path, "wb") as f:
                f.write(pptx_bytes)
            subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf",
                            "--outdir", td, pptx_path],
                           capture_output=True, timeout=30)
            pdf_path = os.path.join(td, "deck.pdf")
            if not os.path.exists(pdf_path):
                return []
            subprocess.run(["pdftoppm", "-jpeg", "-r", "120", pdf_path,
                            os.path.join(td, "slide")],
                           capture_output=True, timeout=30)
            jpgs = sorted(glob.glob(os.path.join(td, "slide-*.jpg")))[:max_slides]
            result = []
            for jp in jpgs:
                with open(jp, "rb") as f:
                    result.append(f.read())
            return result
    except Exception:
        return []