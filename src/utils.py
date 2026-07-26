"""
Utility functions for Streamlit UI styling injection, image packaging,
ZIP downloads, and training history asset loading.
"""

import os
import io
import zipfile
from pathlib import Path
from typing import List, Tuple, Dict, Optional
from PIL import Image
import streamlit as st
from src.config import PALETTE, EPOCH_FACES_DIR, BATCH_FACES_DIR, EPOCH_MILESTONES


def get_width_kwarg(stretch: bool = True) -> dict:
    """Returns width kwarg compatible with current Streamlit version."""
    try:
        import streamlit as st
        from packaging import version
        if version.parse(st.__version__) >= version.parse("1.50.0"):
            return {"width": "stretch" if stretch else "content"}
    except Exception:
        pass
    return {"use_container_width": stretch}


def inject_custom_css():
    """
    Injects custom CSS to transform Streamlit into a modern dark digital art gallery.
    Dark mode (#0B0B0B), editorial typography, warm coral accents (#FF5A5F),
    custom dark cards, and sleek navigation.
    """
    css = f"""
    <style>
    /* Google Fonts Import */
    @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,400;1,600&family=Inter:wght@300;400;500;600;700&family=Playfair+Display:ital,wght@0,400;0,600;0,700;1,400&display=swap');

    /* Color Tokens */
    :root {{
        --bg-canvas: {PALETTE["bg_main"]};
        --bg-secondary: {PALETTE["bg_secondary"]};
        --bg-card: {PALETTE["bg_card"]};
        --bg-card-hover: {PALETTE["bg_card_hover"]};
        --border-color: {PALETTE["border"]};
        --border-hover: {PALETTE["border_hover"]};
        --text-primary: {PALETTE["text_primary"]};
        --text-secondary: {PALETTE["text_secondary"]};
        --text-muted: {PALETTE["text_muted"]};
        --accent: {PALETTE["accent"]};
        --accent-hover: {PALETTE["accent_hover"]};
        --accent-subtle: {PALETTE["accent_subtle"]};
    }}

    /* Global Dark Canvas Reset */
    .stApp {{
        background-color: var(--bg-canvas) !important;
        color: var(--text-primary) !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        -webkit-font-smoothing: antialiased;
    }}

    /* Streamlit Chrome Header & Padding */
    [data-testid="stHeader"] {{
        background-color: transparent !important;
    }}

    .block-container {{
        padding-top: 1.8rem !important;
        padding-bottom: 5rem !important;
        max-width: 1350px !important;
    }}

    /* Typography Hierarchy */
    h1, h2, h3, .serif-title {{
        font-family: 'Playfair Display', 'Cormorant Garamond', Georgia, serif !important;
        color: var(--text-primary) !important;
        font-weight: 500 !important;
        letter-spacing: -0.02em !important;
    }}

    h1 {{
        font-size: 3.4rem !important;
        line-height: 1.12 !important;
        margin-bottom: 0.8rem !important;
    }}

    h2 {{
        font-size: 2.1rem !important;
        line-height: 1.25 !important;
        margin-top: 1.6rem !important;
        margin-bottom: 0.8rem !important;
        font-weight: 500 !important;
    }}

    h3 {{
        font-size: 1.35rem !important;
        line-height: 1.35 !important;
        font-weight: 500 !important;
    }}

    p, span, label, div {{
        font-family: 'Inter', sans-serif !important;
        color: var(--text-secondary);
        font-size: 0.96rem;
        line-height: 1.65;
    }}

    /* Dark Editorial Hero Section */
    .hero-container {{
        padding: 3.5rem 3rem 3rem 3rem;
        background: var(--bg-secondary);
        border: 1px solid var(--border-color);
        border-radius: 4px;
        margin-bottom: 2.5rem;
        text-align: center;
    }}

    .hero-tag {{
        text-transform: uppercase;
        font-size: 0.74rem !important;
        letter-spacing: 0.28em !important;
        color: var(--accent) !important;
        margin-bottom: 1.2rem;
        display: block;
        font-weight: 600;
    }}

    .hero-subtitle {{
        font-family: 'Cormorant Garamond', serif !important;
        font-size: 1.6rem !important;
        color: var(--text-secondary) !important;
        font-style: italic;
        max-width: 760px;
        margin: 0 auto 1.4rem auto;
        line-height: 1.4;
    }}

    .hero-description {{
        max-width: 700px;
        margin: 0 auto 2rem auto;
        color: var(--text-secondary);
        font-size: 0.98rem;
        line-height: 1.7;
    }}

    /* Container & Card Styling Overrides */
    div[data-testid="stContainer"] {{
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 4px !important;
        padding: 1.2rem !important;
        transition: border-color 0.25s ease, transform 0.25s ease;
    }}

    div[data-testid="stContainer"]:hover {{
        border-color: var(--border-hover) !important;
    }}

    /* Buttons Styling */
    .stButton > button, .stDownloadButton > button {{
        background-color: #1A1A1A !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 2px !important;
        padding: 0.65rem 1.6rem !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.82rem !important;
        letter-spacing: 0.14em !important;
        text-transform: uppercase !important;
        font-weight: 600 !important;
        transition: all 0.25s ease-in-out !important;
        box-shadow: none !important;
        cursor: pointer !important;
        white-space: nowrap !important;
    }}

    .stButton > button:hover, .stDownloadButton > button:hover {{
        background-color: var(--accent) !important;
        border-color: var(--accent) !important;
        color: #FFFFFF !important;
        transform: translateY(-1px);
    }}

    /* Primary Accent CTA Button */
    .primary-cta-btn > button {{
        background-color: var(--accent) !important;
        color: #FFFFFF !important;
        border-color: var(--accent) !important;
    }}

    .primary-cta-btn > button:hover {{
        background-color: var(--accent-hover) !important;
        border-color: var(--accent-hover) !important;
    }}

    /* Image Captions */
    .gallery-caption {{
        font-size: 0.74rem !important;
        color: var(--text-muted) !important;
        text-transform: uppercase;
        letter-spacing: 0.14em;
        margin-top: 12px;
        text-align: center;
        font-weight: 600;
    }}

    /* Custom Radio Buttons as Segmented Pills */
    div[data-testid="stRadio"] > label {{
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        color: var(--text-primary) !important;
        margin-bottom: 0.5rem !important;
    }}

    div[data-testid="stRadio"] div[role="radiogroup"] {{
        gap: 0.5rem !important;
    }}

    div[data-testid="stRadio"] div[role="radiogroup"] label {{
        background: var(--bg-secondary) !important;
        border: 1px solid var(--border-color) !important;
        padding: 0.45rem 1rem !important;
        border-radius: 2px !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
        font-size: 0.85rem !important;
        color: var(--text-secondary) !important;
    }}

    div[data-testid="stRadio"] div[role="radiogroup"] label:hover {{
        border-color: var(--border-hover) !important;
        color: var(--text-primary) !important;
    }}

    div[data-testid="stRadio"] div[role="radiogroup"] label[aria-checked="true"] {{
        background: var(--accent) !important;
        border-color: var(--accent) !important;
        color: #FFFFFF !important;
    }}

    /* Hide standard radio dot indicator inside custom radio buttons */
    div[data-testid="stRadio"] div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] {{
        margin-left: -0.2rem !important;
    }}

    /* Input & Checkbox Styling */
    div[data-testid="stCheckbox"] label span {{
        color: var(--text-primary) !important;
        font-weight: 500;
    }}

    div[data-testid="stNumberInput"] input {{
        background-color: var(--bg-secondary) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 2px !important;
    }}

    /* Spec Cards in Model Info */
    .spec-card {{
        background-color: var(--bg-card);
        border: 1px solid var(--border-color);
        padding: 1.6rem 1.2rem;
        text-align: center;
        border-radius: 4px;
        height: 100%;
        transition: border-color 0.2s ease;
    }}

    .spec-card:hover {{
        border-color: var(--border-hover);
    }}

    .spec-label {{
        font-size: 0.72rem !important;
        text-transform: uppercase;
        letter-spacing: 0.16em;
        color: var(--text-muted) !important;
        margin-bottom: 0.5rem;
        font-weight: 600;
    }}

    .spec-value {{
        font-family: 'Playfair Display', serif !important;
        font-size: 1.45rem !important;
        color: var(--text-primary) !important;
        font-weight: 600;
    }}

    /* Streamlit Sidebar Customization */
    section[data-testid="stSidebar"] {{
        background-color: var(--bg-secondary) !important;
        border-right: 1px solid var(--border-color) !important;
    }}

    section[data-testid="stSidebar"] .stButton > button {{
        background-color: transparent !important;
        color: var(--text-secondary) !important;
        border: 1px solid transparent !important;
        text-align: left !important;
        justify-content: flex-start !important;
        padding: 0.65rem 1.2rem !important;
        font-size: 0.88rem !important;
        letter-spacing: 0.08em !important;
        font-weight: 500 !important;
        border-radius: 2px !important;
        margin-bottom: 0.3rem !important;
    }}

    section[data-testid="stSidebar"] .stButton > button:hover {{
        background-color: var(--bg-card) !important;
        color: var(--text-primary) !important;
        border-color: var(--border-color) !important;
        transform: none !important;
    }}

    /* Active Sidebar Navigation Item Styling */
    .active-nav-btn > button {{
        background-color: var(--bg-card) !important;
        color: var(--accent) !important;
        border-left: 3px solid var(--accent) !important;
        border-top: 1px solid var(--border-color) !important;
        border-right: 1px solid var(--border-color) !important;
        border-bottom: 1px solid var(--border-color) !important;
        font-weight: 600 !important;
    }}

    /* Header Divider Line */
    .editorial-divider {{
        height: 1px;
        background-color: var(--border-color);
        margin: 2.2rem 0;
        border: none;
    }}

    /* Visual Flow Pipeline Diagram */
    .pipeline-container {{
        display: flex;
        align-items: center;
        justify-content: space-around;
        background-color: var(--bg-secondary);
        border: 1px solid var(--border-color);
        padding: 2.5rem 1.5rem;
        margin: 2rem 0;
        flex-wrap: wrap;
        gap: 1.5rem;
        border-radius: 4px;
    }}

    .pipeline-node {{
        background-color: var(--bg-card);
        border: 1px solid var(--border-color);
        padding: 1.4rem 2.2rem;
        text-align: center;
        min-width: 150px;
        border-radius: 4px;
    }}

    .pipeline-node-title {{
        font-family: 'Playfair Display', serif !important;
        font-size: 1.25rem !important;
        color: var(--text-primary) !important;
    }}

    .pipeline-arrow {{
        font-family: 'Cormorant Garamond', serif !important;
        font-size: 2rem;
        color: var(--accent);
    }}

    /* Social Links Links */
    .social-links-container a {{
        color: var(--accent) !important;
        text-decoration: none !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.05em !important;
        transition: color 0.2s ease !important;
    }}

    .social-links-container a:hover {{
        color: var(--accent-hover) !important;
        text-decoration: underline !important;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def convert_image_to_bytes(img: Image.Image, format_name: str = "PNG") -> bytes:
    """Converts a PIL Image object to raw bytes buffer for downloading."""
    buf = io.BytesIO()
    img.save(buf, format=format_name)
    return buf.getvalue()


def create_zip_download(images: List[Image.Image], prefix: str = "generated_face") -> bytes:
    """Packages a list of PIL Images into an in-memory ZIP file buffer."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for idx, img in enumerate(images):
            img_byte_arr = io.BytesIO()
            img.save(img_byte_arr, format="PNG")
            zf.writestr(f"{prefix}_{idx+1:03d}.png", img_byte_arr.getvalue())
    return buf.getvalue()


def load_epoch_evolution_images() -> List[Tuple[int, Image.Image]]:
    """
    Scans generated_faces folder for epoch milestone images.
    Returns list of tuples: [(epoch_num, PIL Image)]
    """
    results = []
    if not EPOCH_FACES_DIR.exists():
        return results

    for ep in EPOCH_MILESTONES:
        filename = f"epoch_{ep:04d}.png"
        filepath = EPOCH_FACES_DIR / filename
        if filepath.exists():
            try:
                img = Image.open(filepath)
                results.append((ep, img))
            except Exception:
                pass

    if not results and EPOCH_FACES_DIR.exists():
        all_pngs = sorted(list(EPOCH_FACES_DIR.glob("epoch_*.png")))
        for p in all_pngs[:8]:
            try:
                num_str = p.stem.replace("epoch_", "")
                ep_num = int(num_str) if num_str.isdigit() else 0
                results.append((ep_num, Image.open(p)))
            except Exception:
                pass

    return results


def load_batch_samples(count: int = 4) -> List[Image.Image]:
    """Loads pre-generated sample faces from batch_faces folder for visual showcase."""
    images = []
    if BATCH_FACES_DIR.exists():
        files = sorted(list(BATCH_FACES_DIR.glob("face_*.png")))
        for f in files[:count]:
            try:
                images.append(Image.open(f))
            except Exception:
                pass
    return images
