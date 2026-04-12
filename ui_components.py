"""
ui_components.py — DeckForge AI v5.0
New in v5:
  - render_example_prompts() — clickable pills that auto-fill the topic input
  - render_tone_selector() — 5-option tone picker
  - render_language_selector() — 11-language dropdown
  - Version updated to v5.0 — Jury Edition
  - Slide preview grid component
"""

import streamlit as st
import random
from config import PPT_THEMES, APP_TITLE, APP_VERSION, APP_DESCRIPTION


def inject_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=Figtree:ital,wght@0,300;0,400;0,500;0,600;1,400&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {
        --forge-bg: #07070F;
        --forge-surface: #0D0D1C;
        --forge-surface-2: #131327;
        --forge-border: rgba(255,255,255,0.06);
        --forge-border-hover: rgba(255,255,255,0.14);
        --ember: #FF6B35;
        --ember-glow: rgba(255,107,53,0.15);
        --ember-soft: rgba(255,107,53,0.08);
        --teal: #4ECDC4;
        --teal-glow: rgba(78,205,196,0.15);
        --gold: #F7C948;
        --text-1: #EAEAF2;
        --text-2: #9090A8;
        --text-3: #50506A;
        --font-display: 'Syne', sans-serif;
        --font-body: 'Figtree', sans-serif;
        --font-mono: 'JetBrains Mono', monospace;
        --radius: 14px;
        --radius-sm: 8px;
        --radius-lg: 22px;
        --transition: cubic-bezier(0.4, 0, 0.2, 1);
    }

    /* ══ BASE ══ */
    html, body { overflow-x: hidden !important; max-width: 100vw !important; }
    .stApp { background: var(--forge-bg) !important; color: var(--text-1); overflow-x: hidden !important; }
    .stApp > header { display: none !important; }
    section[data-testid="stMain"] { overflow-x: hidden !important; }

    /* Desktop: centred, max 900px */
    .block-container {
        overflow-x: hidden !important;
        padding-top: 0 !important;
        /* Fluid up to 900 px — grows on wide screens, shrinks on narrow ones */
        max-width: min(900px, 100%) !important;
        width: 100% !important;
        margin-left: auto !important;
        margin-right: auto !important;
        box-sizing: border-box !important;
    }
    #MainMenu, footer, .stDeployButton, [data-testid="collapsedControl"] { display: none !important; }
    ::-webkit-scrollbar { width: 4px; }
    ::-webkit-scrollbar-track { background: var(--forge-bg); }
    ::-webkit-scrollbar-thumb { background: #252540; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--ember); }

    /* ══ NAVBAR ══ */
    .navbar {
        display: flex; align-items: center; justify-content: space-between;
        padding: 14px 28px; background: rgba(7,7,15,0.9);
        backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
        border-bottom: 1px solid var(--forge-border);
        position: sticky; top: 0; z-index: 100;
        /* Pull navbar edge-to-edge relative to the container's own padding.
           Streamlit "centered" layout injects ~1rem side padding on desktop.
           We cancel it here; mobile overrides apply their own values below. */
        margin: 0 -1rem;
        animation: nav-in 0.5s var(--transition) both;
    }
    @keyframes nav-in { from{opacity:0;transform:translateY(-10px);} to{opacity:1;transform:translateY(0);} }
    .nav-logo { display:flex;align-items:center;gap:10px;font-family:var(--font-display);font-weight:700;font-size:1.1rem;color:var(--text-1); }
    .nav-logo .logo-icon { width:34px;height:34px;border-radius:9px;background:linear-gradient(135deg,var(--ember) 0%,var(--gold) 100%);display:flex;align-items:center;justify-content:center;font-size:1rem;flex-shrink:0; }
    .nav-links { display:flex;align-items:center;gap:4px; }
    .nav-link { font-family:var(--font-body);font-size:0.82rem;color:var(--text-3);padding:6px 14px;border-radius:8px;transition:all 0.2s ease; }
    .nav-link:hover { color:var(--text-1);background:var(--forge-surface); }
    .nav-link.active { color:var(--ember);background:var(--ember-soft); }
    .nav-actions { display:flex;align-items:center;gap:8px; }
    .nav-btn { font-family:var(--font-body);font-size:0.8rem;padding:8px 20px;border-radius:8px;cursor:pointer;transition:all 0.25s var(--transition);border:none; }
    .nav-btn.signup { color:#fff;background:linear-gradient(135deg,var(--ember) 0%,#E05520 100%);font-weight:600; }
    .nav-btn.signup:hover { transform:translateY(-1px);box-shadow:0 6px 20px rgba(255,107,53,0.35); }

    /* ══ HERO ══ */
    .hero-wrap {
        position:relative; text-align:center;
        padding: 4rem 2rem 2.5rem; overflow:hidden;
        /* Same edge-to-edge trick as navbar — overridden on mobile */
        margin: 0 -1rem;
    }
    .hero-wrap::before {
        content:''; position:absolute; top:-40%; left:-20%; width:140%; height:200%;
        background:
            radial-gradient(ellipse 700px 500px at 30% 50%, rgba(255,107,53,0.07) 0%, transparent 70%),
            radial-gradient(ellipse 600px 400px at 70% 50%, rgba(78,205,196,0.05) 0%, transparent 70%),
            radial-gradient(ellipse 400px 300px at 50% 80%, rgba(247,201,72,0.04) 0%, transparent 70%);
        animation: hero-drift 14s ease-in-out infinite alternate; pointer-events:none;
    }
    @keyframes hero-drift { 0%{transform:translate(0,0) scale(1);} 100%{transform:translate(-2%,-1.5%) scale(1.04);} }
    .hero-wrap::after {
        content:''; position:absolute; inset:0;
        background-image: linear-gradient(rgba(255,255,255,0.012) 1px,transparent 1px),
                          linear-gradient(90deg,rgba(255,255,255,0.012) 1px,transparent 1px);
        background-size: 64px 64px; pointer-events:none;
        mask-image: radial-gradient(ellipse 70% 70% at 50% 40%, black 20%, transparent 70%);
        -webkit-mask-image: radial-gradient(ellipse 70% 70% at 50% 40%, black 20%, transparent 70%);
    }
    .hero-badge {
        display:inline-flex; align-items:center; gap:8px; padding:7px 18px;
        background:var(--ember-soft); border:1px solid rgba(255,107,53,0.22);
        border-radius:100px; font-family:var(--font-mono); font-size:0.7rem;
        color:var(--ember); letter-spacing:0.8px; text-transform:uppercase;
        margin-bottom:1.8rem; animation:fade-up 0.6s var(--transition) both; position:relative; z-index:1;
    }
    .badge-dot { width:6px;height:6px;background:var(--ember);border-radius:50%;animation:badge-pulse 2s ease-in-out infinite; }
    @keyframes badge-pulse { 0%,100%{box-shadow:0 0 0 0 rgba(255,107,53,0.5);}50%{box-shadow:0 0 0 6px rgba(255,107,53,0);} }
    .hero-title {
        font-family:var(--font-display); font-size:clamp(2.4rem,6vw,4.2rem);
        font-weight:800; line-height:1.05; margin:0 0 0.8rem;
        letter-spacing:-2px; position:relative; z-index:1;
        animation:fade-up 0.7s var(--transition) 0.1s both;
    }
    .hero-title-line1 { color: var(--text-1); display:block; }
    .forge-accent { background:linear-gradient(135deg,var(--ember) 0%,var(--gold) 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text; }
    .hero-sub { font-family:var(--font-body);font-size:1.05rem;color:var(--text-2);max-width:500px;margin:0 auto 2.2rem;line-height:1.7;text-align:center;animation:fade-up 0.7s var(--transition) 0.2s both;position:relative;z-index:1; }
    @keyframes fade-up { from{opacity:0;transform:translateY(20px);}to{opacity:1;transform:translateY(0);} }

    /* ══ HERO INPUT BOX ══ */
    .hero-input-glass {
        width:100%; max-width:660px; margin:0 auto 1.4rem;
        background:rgba(13,13,28,0.95); border:1px solid rgba(255,255,255,0.12);
        border-radius:var(--radius-lg); padding:6px 6px 6px 20px;
        display:flex; align-items:center; gap:8px;
        backdrop-filter:blur(16px); transition:border-color 0.3s, box-shadow 0.3s;
        position:relative; z-index:2; animation:fade-up 0.7s var(--transition) 0.3s both;
        flex-wrap:nowrap;
    }
    .hero-input-glass:focus-within { border-color:rgba(255,107,53,0.5); box-shadow:0 0 0 4px rgba(255,107,53,0.08); }
    .hero-input-glass input { flex:1;background:transparent;border:none;outline:none;font-family:var(--font-body);font-size:0.95rem;color:var(--text-1);padding:10px 0;min-width:0; }
    .hero-input-glass input::placeholder { color:var(--text-3); }

    /* ══ STATS BAR ══ */
    .stats-bar {
        display:flex; justify-content:center; gap:clamp(1.5rem,5vw,4rem);
        flex-wrap:wrap; padding:20px 2rem;
        background:var(--forge-surface); border-top:1px solid var(--forge-border);
        border-bottom:1px solid var(--forge-border); margin:0 -1rem;
    }
    .stat-item { text-align:center; }
    .stat-val { font-family:var(--font-display);font-size:1.6rem;font-weight:800;color:var(--text-1);line-height:1; }
    .stat-lbl { font-family:var(--font-mono);font-size:0.6rem;color:var(--text-3);margin-top:3px;letter-spacing:0.5px;text-transform:uppercase; }

    /* ══ HERO EXAMPLE PILLS ══ */
    .hero-features { display:flex;justify-content:center;gap:8px;flex-wrap:wrap;margin-bottom:0.5rem;animation:fade-up 0.7s var(--transition) 0.4s both;position:relative;z-index:1; }
    .feature-pill { display:inline-flex;align-items:center;gap:5px;padding:5px 13px;background:var(--forge-surface);border:1px solid var(--forge-border);border-radius:100px;font-family:var(--font-body);font-size:0.7rem;color:var(--text-2);cursor:pointer;transition:all 0.2s; }
    .feature-pill:hover { border-color:rgba(255,107,53,.3);color:var(--ember);background:var(--ember-soft); }

    /* ══ EXAMPLE PROMPTS ══ */
    .example-label { font-family:var(--font-mono);font-size:0.62rem;color:var(--text-3);letter-spacing:0.8px;text-transform:uppercase;margin-bottom:0.6rem; }
    .example-pills { display:flex;flex-wrap:wrap;gap:8px; }
    .example-pill { display:inline-flex;align-items:center;gap:6px;padding:6px 14px;background:var(--forge-surface);border:1px solid var(--forge-border);border-radius:100px;font-family:var(--font-body);font-size:0.75rem;color:var(--text-2);cursor:pointer;transition:all 0.2s;white-space:normal; }
    .example-pill:hover { border-color:var(--ember);color:var(--text-1);background:var(--ember-soft); }

    /* ══ TONE SELECTOR ══ */
    .tone-row { display:flex;gap:8px;flex-wrap:wrap;margin:6px 0; }
    .tone-chip { padding:6px 14px;border-radius:100px;font-size:0.75rem;font-family:var(--font-body);border:1px solid var(--forge-border);color:var(--text-2);background:var(--forge-surface);cursor:pointer;transition:all 0.2s ease; }
    .tone-chip.active { border-color:var(--ember);color:var(--ember);background:var(--ember-soft); }

    /* ══ MODE SELECTOR ══ */
    .mode-selector { display:flex;gap:14px;justify-content:center;margin:1.8rem 0 1rem; }
    .mode-card { flex:1;max-width:320px;padding:1.5rem;border-radius:var(--radius);background:var(--forge-surface);border:1px solid var(--forge-border);cursor:pointer;transition:all 0.25s var(--transition);text-align:center;position:relative;overflow:hidden; }
    .mode-card::before { content:'';position:absolute;inset:0;background:linear-gradient(135deg,rgba(255,107,53,0.05),transparent);opacity:0;transition:opacity 0.3s; }
    .mode-card:hover,.mode-card.active { border-color:var(--ember);background:var(--ember-soft);transform:translateY(-3px);box-shadow:0 10px 36px rgba(255,107,53,0.1); }
    .mode-card:hover::before,.mode-card.active::before { opacity:1; }
    .mode-icon { font-size:2.2rem;margin-bottom:0.6rem; }
    .mode-title { font-family:var(--font-display);font-size:1.1rem;font-weight:700;color:var(--text-1);margin-bottom:0.3rem; }
    .mode-desc { font-family:var(--font-body);font-size:0.8rem;color:var(--text-3);line-height:1.5; }

    /* ══ SECTION HEADER ══ */
    .section-header { font-family:var(--font-mono);font-size:0.62rem;color:var(--text-3);letter-spacing:1.2px;text-transform:uppercase;padding:12px 0 6px;border-bottom:1px solid var(--forge-border);margin-bottom:10px; }

    /* ══ THEME PICKER ══ */
    .theme-grid { display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px; }
    .theme-card { padding:10px 12px;border-radius:var(--radius-sm);background:var(--forge-surface);border:1px solid var(--forge-border);cursor:pointer;transition:all 0.2s ease; }
    .theme-card:hover,.theme-card.active { border-color:var(--ember);background:var(--ember-soft); }
    .theme-name { font-family:var(--font-body);font-size:0.78rem;font-weight:500;color:var(--text-1);margin-bottom:5px; }
    .theme-swatches { display:flex;gap:4px; }
    .swatch { width:14px;height:14px;border-radius:4px;border:1px solid rgba(255,255,255,0.1); }

    /* ══ PIPELINE ══ */
    .pipeline-step { display:flex;align-items:center;gap:10px;padding:6px 0; }
    .pipeline-dot { width:10px;height:10px;border-radius:50%;flex-shrink:0; }
    .pipeline-dot.done { background:var(--teal); }
    .pipeline-dot.active { background:var(--ember);animation:badge-pulse 1.5s infinite; }
    .pipeline-dot.pending { background:var(--forge-surface-2);border:1px solid var(--forge-border); }
    .pipeline-label { font-family:var(--font-body);font-size:0.8rem; }
    .pipeline-label.done { color:var(--teal); }
    .pipeline-label.active { color:var(--ember); }
    .pipeline-label.pending { color:var(--text-3); }

    /* ══ STATUS / RESULT ══ */
    .status-card { background:var(--forge-surface);border:1px solid var(--forge-border);border-radius:var(--radius);padding:14px 18px;margin:8px 0; }
    .status-step { font-family:var(--font-mono);font-size:0.65rem;color:var(--ember);letter-spacing:1px;margin-bottom:4px; }
    .status-text { font-family:var(--font-body);font-size:0.9rem;color:var(--text-2); }
    .result-banner { display:flex;align-items:center;gap:14px;background:linear-gradient(135deg,rgba(78,205,196,0.08),rgba(78,205,196,0.03));border:1px solid rgba(78,205,196,0.2);border-radius:var(--radius);padding:16px 20px;margin:12px 0; }
    .result-icon { font-size:1.8rem; }
    .result-text { font-family:var(--font-display);font-size:1.1rem;font-weight:700;color:var(--teal); }
    .result-sub { font-family:var(--font-mono);font-size:0.68rem;color:var(--text-3);margin-top:3px; }

    /* ══ SLIDE PREVIEW ══ */
    .preview-grid { display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;margin:14px 0; }
    .preview-card { background:var(--forge-surface);border:1px solid var(--forge-border);border-radius:var(--radius);overflow:hidden;transition:transform 0.2s ease; }
    .preview-card:hover { transform:translateY(-2px);border-color:var(--ember); }
    .preview-label { font-family:var(--font-mono);font-size:0.6rem;color:var(--text-3);padding:5px 10px;border-top:1px solid var(--forge-border); }

    /* ══ STATS BADGE ══ */
    .gen-stats { display:flex;gap:16px;flex-wrap:wrap;padding:12px 18px;background:var(--forge-surface);border-radius:var(--radius-sm);border:1px solid var(--forge-border);margin:8px 0;justify-content:center; }
    .gen-stat { text-align:center; }
    .gen-stat-val { font-family:var(--font-mono);font-size:0.95rem;font-weight:600;color:var(--text-1); }
    .gen-stat-lbl { font-family:var(--font-body);font-size:0.65rem;color:var(--text-3);margin-top:1px; }

    /* ══ HELP ══ */
    .help-card { background:var(--forge-surface);border:1px solid var(--forge-border);border-radius:var(--radius-sm);padding:12px 16px;margin:6px 0; }
    .help-q { font-family:var(--font-body);font-size:0.85rem;font-weight:600;color:var(--text-1);margin-bottom:5px; }
    .help-a { font-family:var(--font-body);font-size:0.8rem;color:var(--text-3);line-height:1.6; }

    /* ══ FOOTER ══ */
    .site-footer { margin-top:4rem;padding:3rem 0 2rem;border-top:1px solid var(--forge-border); }
    .footer-grid { display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:2rem;margin-bottom:2rem; }
    .footer-col h4 { font-family:var(--font-display);font-size:0.9rem;font-weight:700;color:var(--text-1);margin-bottom:0.75rem; }
    .footer-col p { font-family:var(--font-body);font-size:0.78rem;color:var(--text-3);line-height:1.7; }
    .footer-col a { display:block;font-family:var(--font-body);font-size:0.78rem;color:var(--text-3);text-decoration:none;margin-bottom:6px;transition:color 0.2s; }
    .footer-col a:hover { color:var(--ember); }
    .footer-bottom { border-top:1px solid var(--forge-border);padding-top:1rem;text-align:center;font-family:var(--font-mono);font-size:0.65rem;color:var(--text-3); }

    /* ══ PARTICLES ══ */
    .particles { position:fixed;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:0;overflow:hidden; }
    .particle { position:absolute;border-radius:50%;animation:float-up linear infinite; }
    @keyframes float-up { 0%{transform:translateY(100vh) scale(0);opacity:0;}10%{opacity:1;}90%{opacity:0.6;}100%{transform:translateY(-100px) scale(1);opacity:0;} }

    /* ══ LIVE STATUS TICKER ══ */
    .ticker-wrap { background:var(--forge-surface);border:1px solid rgba(255,107,53,0.2);border-radius:var(--radius);padding:20px 24px;margin:10px 0;text-align:center; }
    .ticker-engine { font-family:var(--font-mono);font-size:0.62rem;color:var(--ember);letter-spacing:1.2px;text-transform:uppercase;margin-bottom:8px; }
    .ticker-text { font-family:var(--font-body);font-size:0.95rem;color:var(--text-1);min-height:1.4rem;transition:opacity 0.3s ease; }
    .ticker-bar-wrap { margin-top:12px;height:3px;background:var(--forge-surface-2);border-radius:2px;overflow:hidden; }
    .ticker-bar { height:100%;border-radius:2px;background:linear-gradient(90deg,var(--ember),var(--gold));animation:ticker-progress var(--dur,20s) linear forwards; }
    @keyframes ticker-progress { from{width:2%;} to{width:96%;} }
    .ticker-steps { display:flex;justify-content:center;gap:18px;margin-top:14px;flex-wrap:wrap; }
    .ticker-step { display:flex;align-items:center;gap:6px;font-family:var(--font-body);font-size:0.75rem; }
    .ticker-step.done  { color:var(--teal); }
    .ticker-step.active{ color:var(--ember); }
    .ticker-step.pending{ color:var(--text-3); }
    .ticker-dot { width:7px;height:7px;border-radius:50%;flex-shrink:0; }
    .ticker-dot.done   { background:var(--teal); }
    .ticker-dot.active { background:var(--ember);animation:badge-pulse 1.2s infinite; }
    .ticker-dot.pending{ background:var(--forge-surface-2);border:1px solid var(--forge-border); }

    /* ══ DEMO EXAMPLES BANNER ══ */
    .demo-banner { background:linear-gradient(135deg,rgba(247,201,72,0.06),rgba(255,107,53,0.04));border:1px solid rgba(247,201,72,0.18);border-radius:var(--radius);padding:18px 22px;margin:10px 0; }
    .demo-banner-title { font-family:var(--font-display);font-size:0.95rem;font-weight:700;color:var(--gold);margin-bottom:4px; }
    .demo-banner-sub { font-family:var(--font-body);font-size:0.78rem;color:var(--text-3);margin-bottom:14px; }
    .demo-cards { display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px; }
    .demo-card { background:var(--forge-surface);border:1px solid var(--forge-border);border-radius:var(--radius-sm);padding:12px 14px;cursor:pointer;transition:all 0.2s ease; }
    .demo-card:hover { border-color:var(--gold);background:rgba(247,201,72,0.05); }
    .demo-card-icon { font-size:1.4rem;margin-bottom:6px; }
    .demo-card-name { font-family:var(--font-body);font-size:0.8rem;font-weight:500;color:var(--text-1);margin-bottom:3px; }
    .demo-card-meta { font-family:var(--font-mono);font-size:0.62rem;color:var(--text-3); }

    /* ══ ERROR CARD ══ */
    .error-card { background:rgba(255,60,60,0.06);border:1px solid rgba(255,60,60,0.2);border-radius:var(--radius);padding:18px 22px;margin:10px 0;text-align:center; }
    .error-title { font-family:var(--font-display);font-size:1rem;font-weight:700;color:#FF6B6B;margin-bottom:6px; }
    .error-msg { font-family:var(--font-body);font-size:0.82rem;color:var(--text-3);margin-bottom:14px;line-height:1.6; }

    /* ══ STREAMLIT OVERRIDES ══ */
    div[data-testid="stButton"] > button {
        font-family: var(--font-display) !important; font-weight: 600 !important;
        border-radius: var(--radius-sm) !important; transition: all 0.25s !important;
    }
    div[data-testid="stButton"] > button[kind="primary"] {
        background: linear-gradient(135deg, var(--ember), #E05520) !important;
        border: none !important; color: #fff !important;
    }
    div[data-testid="stButton"] > button[kind="primary"]:hover { transform:translateY(-1px) !important; box-shadow:0 6px 20px rgba(255,107,53,0.4) !important; }
    div[data-testid="stTextInput"] input, div[data-testid="stTextArea"] textarea {
        background: var(--forge-surface) !important; border: 1px solid var(--forge-border) !important;
        border-radius: var(--radius-sm) !important; color: var(--text-1) !important;
        font-family: var(--font-body) !important;
    }
    div[data-testid="stTextInput"] input:focus, div[data-testid="stTextArea"] textarea:focus {
        border-color: rgba(255,107,53,0.5) !important; box-shadow: 0 0 0 3px rgba(255,107,53,0.08) !important;
    }
    div[data-testid="stSelectbox"] > div { background: var(--forge-surface) !important; border: 1px solid var(--forge-border) !important; border-radius: var(--radius-sm) !important; }
    .stDownloadButton > button { background: linear-gradient(135deg,var(--teal),#3BBDB5) !important; color: #07070F !important; font-weight: 700 !important; border: none !important; border-radius: var(--radius-sm) !important; }
    div[data-testid="stExpander"] { background: var(--forge-surface) !important; border: 1px solid var(--forge-border) !important; border-radius: var(--radius) !important; }

    /* ══════════ TABLET  (≤ 1024 px) ══════════
       Streamlit's "centered" layout already uses ~1rem side padding uniformly.
       Slight tweak for mid-size screens.                                      */
    @media (max-width: 1024px) and (min-width: 769px) {
        .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
        .navbar  { margin: 0 -1rem; padding: 12px 20px; }
        .hero-wrap { margin: 0 -1rem; padding: 3.5rem 1.5rem 2rem; }
        .stats-bar { margin: 0 -1rem; }
    }

    /* ══════════ MOBILE  (≤ 768 px) ══════════ */
    @media (max-width: 768px) {
        /* Prevent any horizontal overflow */
        html, body, .stApp,
        section[data-testid="stMain"],
        .block-container {
            overflow-x: hidden !important;
            max-width: 100vw !important;
        }

        /* Container: tight, full-width, no fixed max */
        .block-container {
            padding: 0 0.75rem 2rem !important;
            max-width: 100% !important;
            width: 100% !important;
        }

        /* Streamlit columns become wrapping rows */
        div[data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 6px !important; }
        div[data-testid="column"] { min-width: 140px !important; flex: 1 1 140px !important; }

        /* Buttons: full-width, touch-friendly */
        div[data-testid="stButton"] > button { padding: 10px 14px !important; font-size: 0.84rem !important; width: 100% !important; }
        .stDownloadButton > button { width: 100% !important; }

        /* ── Navbar ──
           Streamlit injects ~0.75rem container padding on mobile.
           Use a small negative margin to cancel it, making navbar edge-to-edge. */
        .navbar {
            flex-wrap: wrap;
            gap: 6px;
            padding: 10px 16px;
            margin: 0 -0.75rem;  /* match .block-container padding */
        }
        .nav-links { display: none; }           /* hide desktop nav links */
        .nav-actions { gap: 4px; }
        .nav-btn { padding: 6px 12px; font-size: 0.72rem; }

        /* ── Hero ── */
        .hero-wrap { padding: 2.5rem 1rem 1.8rem; margin: 0 -0.75rem; }
        .hero-title { font-size: 2rem !important; letter-spacing: -0.5px !important; }
        .hero-sub { font-size: 0.88rem; }
        .hero-input-glass {
            flex-wrap: wrap;
            padding: 10px 12px;
            border-radius: var(--radius);
            margin: 0 0 1rem;
            width: 100%;
            box-sizing: border-box;
        }
        .hero-input-glass input { width: 100%; }
        .hero-features { gap: 6px; }
        .feature-pill { font-size: 0.62rem; padding: 4px 10px; }

        /* ── Stats bar ── */
        .stats-bar { gap: 1.2rem; padding: 16px 1rem; margin: 0 -0.75rem; }
        .stat-val { font-size: 1.3rem; }

        /* ── Mode cards ── */
        .mode-selector { flex-direction: column; gap: 10px; }
        .mode-card { max-width: 100% !important; }

        /* ── Controls ── */
        .example-pills { flex-wrap: wrap; gap: 6px; }
        .tone-row { flex-wrap: wrap; gap: 6px; }
        .theme-grid { grid-template-columns: 1fr 1fr !important; }

        /* ── Results ── */
        .preview-grid { grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)) !important; }
        .gen-stats { flex-wrap: wrap; gap: 10px; justify-content: center; }
        .ticker-steps { gap: 10px; flex-wrap: wrap; }
        .demo-cards { grid-template-columns: 1fr 1fr !important; }
        .result-banner { flex-direction: column; text-align: center; gap: 8px; }

        /* ── Footer ── */
        .footer-grid { grid-template-columns: 1fr !important; gap: 16px; text-align: center; }
        .footer-col a { display: inline-block; margin: 0 6px 4px; }
    }

    /* ══════════ SMALL MOBILE  (≤ 480 px) ══════════ */
    @media (max-width: 480px) {
        .block-container { padding: 0 0.4rem 2rem !important; }

        /* Force single column everywhere */
        div[data-testid="stHorizontalBlock"] { flex-direction: column !important; }
        div[data-testid="column"] { min-width: 100% !important; flex: 1 1 100% !important; }

        /* Tighten negative margins to match the reduced container padding */
        .navbar    { margin: 0 -0.4rem; padding: 10px 12px; }
        .hero-wrap { margin: 0 -0.4rem; padding: 2rem 0.8rem 1.5rem; }
        .stats-bar { margin: 0 -0.4rem; gap: 1rem; }

        .hero-title { font-size: 1.7rem !important; }
        .hero-sub { font-size: 0.8rem; }
        .demo-cards { grid-template-columns: 1fr !important; }
    }
    </style>
    """, unsafe_allow_html=True)


def render_navbar():
    st.markdown(f"""
    <div class="navbar">
        <div class="nav-logo">
            <div class="logo-icon">⚡</div>
            <span>{APP_TITLE}</span>
        </div>
        <div class="nav-links">
            <span class="nav-link active">Generator</span>
            <span class="nav-link">Features</span>
            <span class="nav-link">Themes</span>
            <span class="nav-link">Docs</span>
        </div>
        <div class="nav-actions">
            <span class="nav-btn signup">Launch Free →</span>
        </div>
    </div>""", unsafe_allow_html=True)


def render_hero():
    st.markdown(f"""
    <div class="hero-wrap">
        <div class="hero-badge">
            <div class="badge-dot"></div>
            Glitch Syndicates · AI Hackathon 2025
        </div>
        <h1 class="hero-title">
            <span class="hero-title-line1">Turn any idea into a</span>
            <span class="forge-accent">polished deck</span>
        </h1>
        <p class="hero-sub">
            Describe your topic. DeckForge researches it, writes the content,
            finds real images, and builds a stunning <strong style="color:var(--text-1)">.pptx</strong>
            or <strong style="color:var(--text-1)">.xlsx</strong> — in under 30 seconds.
        </p>
        <div class="hero-features">
            <span class="feature-pill">⚡ Triple AI Engine</span>
            <span class="feature-pill">🎨 15 Themes</span>
            <span class="feature-pill">🌐 11 Languages</span>
            <span class="feature-pill">🖼 Real Images</span>
            <span class="feature-pill">📊 Excel + Charts</span>
            <span class="feature-pill">👁 Live Preview</span>
        </div>
    </div>
    <div class="stats-bar">
        <div class="stat-item"><div class="stat-val">15</div><div class="stat-lbl">Themes</div></div>
        <div class="stat-item"><div class="stat-val">8</div><div class="stat-lbl">Layouts</div></div>
        <div class="stat-item"><div class="stat-val">11</div><div class="stat-lbl">Languages</div></div>
        <div class="stat-item"><div class="stat-val">&lt;30s</div><div class="stat-lbl">Gen Time</div></div>
        <div class="stat-item"><div class="stat-val">3×</div><div class="stat-lbl">AI Engines</div></div>
    </div>""", unsafe_allow_html=True)


def render_mode_selector():
    if "mode" not in st.session_state:
        st.session_state.mode = "ppt"
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🎯  Presentation (.pptx)", use_container_width=True,
                     type="primary" if st.session_state.mode == "ppt" else "secondary"):
            st.session_state.mode = "ppt"
    with col2:
        if st.button("📊  Excel Sheet (.xlsx)", use_container_width=True,
                     type="primary" if st.session_state.mode == "excel" else "secondary"):
            st.session_state.mode = "excel"
    return st.session_state.mode


# ─────────────────────────────────────────────
# NEW: EXAMPLE PROMPTS
# ─────────────────────────────────────────────
def render_example_prompts(prompts: list, key_prefix: str = "ex") -> str | None:
    """
    Render a row of clickable example prompt pills.
    Returns the selected prompt text, or None if nothing was clicked.
    Uses max 2 columns so it works on mobile without overflow.
    """
    st.markdown('<div class="example-label">✦ Try an example</div>', unsafe_allow_html=True)
    col_count = min(2, len(prompts))          # max 2 cols — safe on mobile
    cols = st.columns(col_count)
    for i, (icon, text) in enumerate(prompts):
        with cols[i % col_count]:
            label = f"{icon} {text[:30]}…" if len(text) > 30 else f"{icon} {text}"
            if st.button(label, key=f"{key_prefix}_{i}", use_container_width=True):
                return text
    return None


# ─────────────────────────────────────────────
# NEW: TONE SELECTOR
# ─────────────────────────────────────────────
def render_tone_selector(key: str = "tone") -> str:
    """Renders a radio-style tone selector. Returns selected tone key."""
    from config import TONE_OPTIONS
    tones = list(TONE_OPTIONS.keys())
    selected = st.radio(
        "Presentation tone",
        options=tones,
        index=0,
        horizontal=True,
        key=key,
        help="Controls the language style of your slides",
    )
    return selected


# ─────────────────────────────────────────────
# NEW: LANGUAGE SELECTOR
# ─────────────────────────────────────────────
def render_language_selector(key: str = "lang") -> str:
    """Renders a language dropdown. Returns selected language key."""
    from config import LANGUAGE_OPTIONS
    langs = list(LANGUAGE_OPTIONS.keys())
    selected = st.selectbox(
        "Output language",
        options=langs,
        index=0,
        key=key,
        help="All slide text will be written in the selected language",
    )
    return selected


# ─────────────────────────────────────────────
# NEW: GENERATION STATS CARD
# ─────────────────────────────────────────────
def render_gen_stats(duration: str, engine: str, slide_count: int,
                     img_count: int, language: str, tone: str):
    st.markdown(f"""
    <div class="gen-stats">
        <div class="gen-stat"><div class="gen-stat-val">{duration}</div><div class="gen-stat-lbl">Time</div></div>
        <div class="gen-stat"><div class="gen-stat-val">{engine}</div><div class="gen-stat-lbl">Engine</div></div>
        <div class="gen-stat"><div class="gen-stat-val">{slide_count}</div><div class="gen-stat-lbl">Slides</div></div>
        <div class="gen-stat"><div class="gen-stat-val">{img_count}</div><div class="gen-stat-lbl">Images</div></div>
        <div class="gen-stat"><div class="gen-stat-val">{language}</div><div class="gen-stat-lbl">Language</div></div>
        <div class="gen-stat"><div class="gen-stat-val">{tone}</div><div class="gen-stat-lbl">Tone</div></div>
    </div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# NEW: SLIDE PREVIEW GRID
# ─────────────────────────────────────────────
def render_slide_previews(thumbnails: list[bytes], slides_data: list):
    """Display slide thumbnail images in a responsive grid."""
    if not thumbnails:
        st.info("💡 Slide preview unavailable — LibreOffice not found in environment. Download your .pptx to view.")
        return

    st.markdown('<div class="section-header">Slide Preview</div>', unsafe_allow_html=True)
    cols = st.columns(min(2, len(thumbnails)))   # max 2 — safe on mobile
    for i, thumb in enumerate(thumbnails):
        with cols[i % min(2, len(thumbnails))]:
            title = slides_data[i].get("title", f"Slide {i+1}") if i < len(slides_data) else f"Slide {i+1}"
            st.image(thumb, use_container_width=True,
                     caption=f"{i+1}. {title[:40]}")


# ─────────────────────────────────────────────
# EXISTING COMPONENTS  (updated where needed)
# ─────────────────────────────────────────────

def render_theme_picker():
    st.markdown('<div class="section-header">Choose Theme</div>', unsafe_allow_html=True)
    themes = list(PPT_THEMES.keys())
    if "selected_theme" not in st.session_state:
        st.session_state.selected_theme = themes[0]
    selected = st.selectbox("Theme", themes, key="theme_select", label_visibility="collapsed")
    st.session_state.selected_theme = selected
    return selected


def render_theme_preview(theme_name: str):
    theme = PPT_THEMES.get(theme_name, list(PPT_THEMES.values())[0])
    swatches = "".join(
        f'<div class="swatch" style="background:{c};"></div>'
        for c in [theme["primary"], theme["accent"], theme["bg"], theme["text"]]
    )
    st.markdown(f"""
    <div style="padding:10px;background:var(--forge-surface);border-radius:var(--radius-sm);border:1px solid var(--forge-border);margin-top:8px;">
        <div style="height:48px;border-radius:6px;background:{theme['preview_gradient']};margin-bottom:8px;"></div>
        <div style="display:flex;gap:4px;margin-bottom:6px;">{swatches}</div>
        <span style="font-family:var(--font-display);font-size:0.82rem;font-weight:500;color:{theme['primary']};">{theme['description']}</span>
        <span style="font-family:var(--font-mono);font-size:0.65rem;color:var(--text-3);display:block;margin-top:3px;">Font: {theme['font']}</span>
    </div>""", unsafe_allow_html=True)


def render_excel_theme_preview(theme_name: str, theme: dict):
    st.markdown(f"""
    <div style="border-radius:var(--radius);overflow:hidden;border:1px solid var(--forge-border);">
        <div style="background:#{theme['header_fill']};color:#{theme['header_font']};padding:10px 14px;font-size:0.8rem;font-weight:600;font-family:var(--font-mono);letter-spacing:0.5px;">HEADER ROW</div>
        <div style="background:#{theme['alt_row']};padding:8px 14px;font-size:0.76rem;color:#2C3E50;font-family:var(--font-body);border-bottom:0.5px solid #{theme['border']};">Row 1 — alternate fill</div>
        <div style="background:#FFFFFF;padding:8px 14px;font-size:0.76rem;color:#2C3E50;font-family:var(--font-body);border-bottom:0.5px solid #{theme['border']};">Row 2 — standard</div>
        <div style="background:#{theme['alt_row']};padding:8px 14px;font-size:0.76rem;color:#2C3E50;font-family:var(--font-body);">Row 3 — alternate fill</div>
    </div>""", unsafe_allow_html=True)


def render_pipeline_progress(steps: list):
    html = ""
    for step in steps:
        s = step["status"]
        html += f'<div class="pipeline-step"><div class="pipeline-dot {s}"></div><span class="pipeline-label {s}">{step["label"]}</span></div>'
    st.markdown(html, unsafe_allow_html=True)


def render_status_card(step_name: str, message: str):
    st.markdown(
        f'<div class="status-card"><div class="status-step">{step_name}</div><div class="status-text">{message}</div></div>',
        unsafe_allow_html=True)


def render_result_banner(title: str, subtitle: str = ""):
    sub = f"<div class='result-sub'>{subtitle}</div>" if subtitle else ""
    st.markdown(
        f'<div class="result-banner"><span class="result-icon">✅</span><div><div class="result-text">{title}</div>{sub}</div></div>',
        unsafe_allow_html=True)


def render_particles():
    particles = ""
    for _ in range(18):
        left  = random.randint(0, 100)
        delay = round(random.uniform(0, 15), 1)
        dur   = round(random.uniform(10, 25), 1)
        size  = random.choice([1, 1, 2, 2, 3])
        color = random.choice(["rgba(255,107,53,0.10)","rgba(255,107,53,0.06)",
                               "rgba(78,205,196,0.07)","rgba(247,201,72,0.05)"])
        particles += (f'<div class="particle" style="left:{left}%;width:{size}px;'
                      f'height:{size}px;background:{color};animation-delay:{delay}s;'
                      f'animation-duration:{dur}s"></div>')
    st.markdown(f'<div class="particles">{particles}</div>', unsafe_allow_html=True)


def render_sidebar_brand():
    from config import APP_VERSION
    st.markdown(f"""
    <div style="padding:1.2rem 0 0.5rem;">
        <h2 style="font-family:var(--font-display);font-size:1.35rem;font-weight:700;
                    background:linear-gradient(135deg,#FF6B35 0%,#F7C948 100%);
                    -webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0;">
            ⚡ {APP_TITLE}
        </h2>
        <p style="font-family:var(--font-mono);font-size:0.65rem;color:var(--text-3);margin-top:3px;letter-spacing:0.5px;">{APP_VERSION}</p>
    </div>""", unsafe_allow_html=True)


def render_sidebar_pipeline():
    st.markdown('<div class="section-header">Pipeline</div>', unsafe_allow_html=True)
    steps = [
        ("📝", "You describe your goal"),
        ("🧠", "Claude / Gemini researches"),
        ("🌐", "Language & tone applied"),
        ("🖼️", "Topic-locked AI images"),
        ("🎨", "Modern slide layouts built"),
        ("👁", "Live preview rendered"),
        ("⬇️", "Download .pptx or .xlsx"),
    ]
    html = '<div style="font-family:var(--font-body);font-size:0.8rem;color:var(--text-3);line-height:2.2;">'
    for i, (icon, text) in enumerate(steps, 1):
        html += f'<div style="display:flex;align-items:center;gap:8px;"><span style="font-family:var(--font-mono);font-size:0.65rem;color:var(--text-3);min-width:14px;">{i}.</span><span>{icon}</span><span>{text}</span></div>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def render_help_section():
    st.markdown('<div class="section-header">Help & FAQ</div>', unsafe_allow_html=True)
    faqs = [
        ("How does DeckForge AI work?",
         "Enter any topic, choose your preferences, and click Generate. Claude AI researches the topic, fetches topic-locked images, and builds a polished file — all in under 30 seconds."),
        ("What's new in v5.0?",
         "Live slide previews, tone selector (Professional/Inspirational/etc.), 11-language support including Hindi & Gujarati, topic-locked images (no more random portraits!), and generation stats."),
        ("What API keys do I need?",
         "You need a Gemini API key (free at ai.google.dev). A Claude API key is optional but gives better research quality."),
        ("Can I generate in Hindi or Gujarati?",
         "Yes! Select your language from the dropdown. All slide text, titles, and bullet points will be written in that language."),
        ("Why is the image on my slide wrong?",
         "v5.0 fixes this completely. Every image prompt is now anchored to your specific topic and slide title, with constraints to prevent generic portrait photos."),
        ("What formats are supported?",
         "Presentations: .pptx (PowerPoint compatible). Spreadsheets: .xlsx (Excel/Google Sheets compatible)."),
    ]
    for q, a in faqs:
        st.markdown(
            f'<div class="help-card"><div class="help-q">{q}</div><div class="help-a">{a}</div></div>',
            unsafe_allow_html=True)


def render_live_ticker(step_label: str, message: str, steps: list, duration_s: int = 20):
    """
    Centered live status ticker shown during generation.
    steps: list of {"label": str, "status": "done"|"active"|"pending"}
    duration_s: estimated total seconds — drives the progress bar animation speed.
    """
    steps_html = ""
    for s in steps:
        st_ = s["status"]
        icon = "✓" if st_ == "done" else ("▸" if st_ == "active" else "·")
        steps_html += (
            f'<div class="ticker-step {st_}">'
            f'<div class="ticker-dot {st_}"></div>{icon} {s["label"]}'
            f'</div>'
        )

    st.markdown(f"""
    <div class="ticker-wrap">
        <div class="ticker-engine">⚡ DeckForge AI — {step_label}</div>
        <div class="ticker-text">{message}</div>
        <div class="ticker-bar-wrap">
            <div class="ticker-bar" style="--dur:{duration_s}s"></div>
        </div>
        <div class="ticker-steps">{steps_html}</div>
    </div>""", unsafe_allow_html=True)


# Pre-baked demo file specs — loaded from /demo_files/ folder if present,
# otherwise generated on-the-fly from the embedded research dict below.
DEMO_EXAMPLES = [
    {
        "icon": "⚡",
        "name": "EV Market India 2025",
        "type": "ppt",
        "meta": "10 slides · Midnight Ember · English",
        "topic": "Electric Vehicle Market in India — Opportunities & Challenges 2025",
        "audience": "Investors / VCs",
        "slide_count": 10,
        "tone": "Professional",
        "language": "English",
        "theme": "Midnight Ember",
    },
    {
        "icon": "☀️",
        "name": "Solar Energy Gujarat",
        "type": "ppt",
        "meta": "8 slides · Ocean Depth · English",
        "topic": "Solar Energy Adoption in Gujarat — Policy & Business Case",
        "audience": "Executive Leadership",
        "slide_count": 8,
        "tone": "Inspirational",
        "language": "English",
        "theme": "Ocean Depth",
    },
    {
        "icon": "📊",
        "name": "SaaS Financial Model",
        "type": "excel",
        "meta": "3 sheets · Corporate Blue",
        "topic": "SaaS Financial Model — MRR, Churn, CAC, LTV Dashboard",
        "output_type": "Financial Model",
        "theme": "Corporate Blue",
    },
    {
        "icon": "🚀",
        "name": "AI Startup Pitch",
        "type": "ppt",
        "meta": "12 slides · Neon Circuit · English",
        "topic": "AI Startup Pitch Deck — Series A Fundraise",
        "audience": "Investors / VCs",
        "slide_count": 12,
        "tone": "Sales / Persuasive",
        "language": "English",
        "theme": "Neon Circuit",
    },
]


def render_demo_examples() -> dict | None:
    """
    Renders a 'Load a demo' banner with clickable example cards.
    Returns the selected demo dict if one was clicked, else None.
    """
    st.markdown("""
    <div class="demo-banner">
        <div class="demo-banner-title">🎬 Load a live demo instantly</div>
        <div class="demo-banner-sub">No waiting — click any example to generate it right now</div>
    </div>""", unsafe_allow_html=True)

    cols = st.columns(2)          # 2 cols — fits mobile without overflow
    for i, demo in enumerate(DEMO_EXAMPLES):
        with cols[i % 2]:
            type_badge = "🎯 PPT" if demo["type"] == "ppt" else "📊 Excel"
            if st.button(
                f"{demo['icon']}  {demo['name']}",
                key=f"demo_{i}",
                use_container_width=True,
                help=f"{type_badge} · {demo['meta']}",
            ):
                return demo
    return None


def render_error_card(message: str, show_retry: bool = True, retry_key: str = "retry_btn") -> bool:
    """
    Renders a styled error card.
    Returns True if the user clicks Retry, else False.
    """
    # Map raw errors to friendly messages
    friendly = message
    if "429" in message or "quota" in message.lower():
        friendly = "Rate limit reached — the AI engine is busy. Wait 60 seconds and try again."
        icon = "⏳"
    elif "api key" in message.lower() or "403" in message or "auth" in message.lower():
        friendly = "API key error — check your CLAUDE_API_KEY and GEMINI_API_KEY in the .env file."
        icon = "🔑"
    elif "json" in message.lower() or "parse" in message.lower():
        friendly = "The AI returned an unexpected format. This usually resolves on retry."
        icon = "📄"
    elif "timeout" in message.lower():
        friendly = "Request timed out — try a shorter or simpler topic."
        icon = "⏱️"
    elif "all ai engines failed" in message.lower():
        friendly = "All AI engines failed. Check that at least one API key is set in your .env file."
        icon = "🔌"
    else:
        icon = "❌"

    st.markdown(f"""
    <div class="error-card">
        <div class="error-title">{icon} Something went wrong</div>
        <div class="error-msg">{friendly}</div>
    </div>""", unsafe_allow_html=True)

    if show_retry:
        _, bc, _ = st.columns([2, 1, 2])
        with bc:
            return st.button("🔄 Try Again", key=retry_key,
                             use_container_width=True, type="primary")
    return False


def render_footer(model_name: str = "Gemini"):
    from config import APP_VERSION
    st.markdown(f"""
    <div class="site-footer">
        <div class="footer-grid">
            <div class="footer-col">
                <h4>DeckForge AI</h4>
                <p>AI-powered presentation and spreadsheet generator. Transform plain language into polished, professional files in seconds. Now with multilingual support and live slide previews.</p>
            </div>
            <div class="footer-col">
                <h4>Product</h4>
                <a href="#">Presentations</a>
                <a href="#">Excel Sheets</a>
                <a href="#">Themes</a>
                <a href="#">Languages</a>
            </div>
            <div class="footer-col">
                <h4>Resources</h4>
                <a href="#">Documentation</a>
                <a href="#">Help Center</a>
                <a href="#">Changelog</a>
                <a href="#">Status</a>
            </div>
            <div class="footer-col">
                <h4>Connect</h4>
                <a href="#">GitHub</a>
                <a href="#">Twitter / X</a>
                <a href="#">Discord</a>
                <a href="#">Contact</a>
            </div>
        </div>
        <div class="footer-bottom">
            <p>DeckForge AI {APP_VERSION} · Claude + {model_name} + Streamlit · Hackathon 2025</p>
        </div>
    </div>""", unsafe_allow_html=True)