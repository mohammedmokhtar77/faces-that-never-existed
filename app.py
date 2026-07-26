"""
Realistic Human Face Generation using GAN — Streamlit Dark Digital Art Gallery Application
Main Application Entry Point.
"""

import streamlit as st

# 1. Configure Page Settings
st.set_page_config(
    page_title="Faces That Never Existed | GAN Digital Portrait Exhibition",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

from src.utils import inject_custom_css
from src.generator import load_generator_model
from src.config import DEVELOPER_NAME, DEVELOPER_TITLE, LINKEDIN_URL, GITHUB_URL
from src.components import (
    render_hero,
    render_studio,
    render_gallery,
    render_about_model,
    render_model_info,
    render_training_evolution
)

# 2. Inject Custom Dark Art Gallery Styles
inject_custom_css()

# 3. Load Model with Caching & Error Handling
model, load_err = load_generator_model()

# 4. Navigation Session State Management
if "current_page" not in st.session_state:
    st.session_state["current_page"] = "Studio"

NAV_ITEMS = [
    ("Studio", "Studio"),
    ("Gallery", "Gallery"),
    ("Model Specs", "Model Specs"),
    ("About GAN", "About GAN"),
    ("Training Evolution", "Training Evolution")
]

# 5. Sidebar Navigation Panel & Branding
with st.sidebar:
    st.markdown("""
    <div style="padding: 0.8rem 0 0.2rem 0;">
        <span style="font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.25em; color: var(--accent); font-weight: 600;">
            DIGITAL PORTRAIT EXHIBITION
        </span>
        <h2 style="font-family: 'Playfair Display', serif; margin: 0.3rem 0 1.2rem 0; font-size: 1.7rem; font-weight: 500; color: var(--text-primary);">
            Face Generator
        </h2>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.16em; color: var(--text-muted); margin-bottom: 0.6rem; font-weight: 600;">
        NAVIGATION
    </div>
    """, unsafe_allow_html=True)

    # Render Custom Navigation Buttons (Replaces default st.radio completely)
    for label, page_key in NAV_ITEMS:
        is_active = (st.session_state["current_page"] == page_key)
        if is_active:
            st.markdown('<div class="active-nav-btn">', unsafe_allow_html=True)
            if st.button(label, key=f"nav_btn_{page_key}"):
                st.session_state["current_page"] = page_key
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            if st.button(label, key=f"nav_btn_{page_key}"):
                st.session_state["current_page"] = page_key
                st.rerun()

    st.markdown("""
    <div class="editorial-divider" style="margin: 1.5rem 0 1.2rem 0;"></div>
    <div style="font-size: 0.85rem; color: var(--text-muted); line-height: 1.5;">
        <strong style="color: var(--text-primary);">About this Exhibition</strong><br/>
        An interactive portrait studio exploring machine learning latent space using Deep Convolutional GANs (DCGAN).
    </div>
    """, unsafe_allow_html=True)

    if load_err:
        st.sidebar.warning(f"Note: Demonstration Mode. ({load_err})")
    else:
        st.sidebar.success("DCGAN Generator Loaded")

    # 6. Sidebar Footer with Developer Profile & Social Links
    st.markdown(f"""
    <div class="editorial-divider" style="margin: 1.5rem 0 1rem 0;"></div>
    <div style="padding-bottom: 1rem;">
        <div style="font-size: 0.82rem; color: var(--text-muted); font-weight: 500;">Built by</div>
        <div style="font-size: 0.92rem; color: var(--text-primary); font-weight: 600; margin-bottom: 0.1rem;">{DEVELOPER_NAME}</div>
        <div style="font-size: 0.78rem; color: var(--text-muted); margin-bottom: 0.8rem;">{DEVELOPER_TITLE}</div>
        <div class="social-links-container">
            <a href="{LINKEDIN_URL}" target="_blank" rel="noopener noreferrer">LinkedIn</a> &nbsp;|&nbsp; 
            <a href="{GITHUB_URL}" target="_blank" rel="noopener noreferrer">GitHub</a>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Helper callback for Hero CTA click
def switch_to_studio():
    st.session_state["current_page"] = "Studio"
    st.session_state["trigger_generation"] = True
    st.rerun()

# 7. Main Body Render Logic
active_page = st.session_state.get("current_page", "Studio")

if active_page == "Studio":
    render_hero(on_generate_click_callback=switch_to_studio)
    render_studio(model)

elif active_page == "Gallery":
    render_gallery()

elif active_page == "Model Specs":
    render_model_info()

elif active_page == "About GAN":
    render_about_model()

elif active_page == "Training Evolution":
    render_training_evolution()

# Main Footer
st.markdown(f"""
<div class="editorial-divider"></div>
<div style="text-align: center; font-size: 0.82rem; color: var(--text-muted); padding: 1rem 0 2rem 0;">
    &copy; 2026 Realistic Human Face Generation GAN Project &bull; Built by <strong style="color: var(--text-secondary);">{DEVELOPER_NAME}</strong> &bull; <a href="{LINKEDIN_URL}" target="_blank" style="color: var(--accent); text-decoration: none;">LinkedIn</a> | <a href="{GITHUB_URL}" target="_blank" style="color: var(--accent); text-decoration: none;">GitHub</a>
</div>
""", unsafe_allow_html=True)
