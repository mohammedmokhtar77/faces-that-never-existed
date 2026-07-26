"""
Modular UI Components for the Streamlit Portrait Gallery Application.
Renders Hero, Studio Controls, Gallery Lightbox, Model Specs, About GAN, and Evolution Timeline.
"""

from typing import List, Optional, Callable
import streamlit as st
from PIL import Image

from src.generator import generate_faces
from src.config import DEVELOPER_NAME, DEVELOPER_TITLE, LINKEDIN_URL, GITHUB_URL
from src.utils import (
    get_width_kwarg,
    convert_image_to_bytes,
    create_zip_download,
    load_epoch_evolution_images,
    load_batch_samples
)


def render_hero(on_generate_click_callback: Optional[Callable] = None):
    """Renders the dark editorial Hero Section."""
    st.markdown("""
    <div class="hero-container">
        <span class="hero-tag">Generative Adversarial Networks &bull; Digital Art Exhibition</span>
        <h1>Faces That Never Existed</h1>
        <p class="hero-subtitle">
            Exploring synthetic human portraiture created through machine learning latent space.
        </p>
        <p class="hero-description">
            This digital gallery showcases high-fidelity human portraits synthesized entirely by a Deep Convolutional GAN (DCGAN). 
            None of the individuals displayed here exist in reality; each face is generated from a 128-dimensional random latent vector.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Hero Visual Showcase: Curated Portrait Grid
    sample_faces = load_batch_samples(count=4)
    if sample_faces:
        cols = st.columns(len(sample_faces))
        for idx, (col, img) in enumerate(zip(cols, sample_faces)):
            with col:
                st.image(img, **get_width_kwarg(True))
                st.markdown(f'<div class="gallery-caption">EXHIBIT #0{idx+1} &bull; DCGAN</div>', unsafe_allow_html=True)

    # Primary CTA Button
    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.markdown('<div class="primary-cta-btn">', unsafe_allow_html=True)
        if st.button("Generate Faces", key="hero_cta_btn", **get_width_kwarg(True)):
            if on_generate_click_callback:
                on_generate_click_callback()
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="editorial-divider"></div>', unsafe_allow_html=True)


def render_studio(model):
    """Renders the Interactive Generation Studio."""
    st.markdown("""
    <div style="margin-bottom: 1.2rem;">
        <h2>Generation Studio</h2>
        <p style="color: var(--text-secondary);">Generate new synthetic portraits from latent space.</p>
    </div>
    """, unsafe_allow_html=True)

    # Check if trigger_generation flag is set from Hero CTA
    should_auto_generate = st.session_state.get("trigger_generation", False)
    if should_auto_generate:
        st.session_state["trigger_generation"] = False

    # Clean Control Panel
    with st.container(border=True):
        col_count, col_seed, col_btn = st.columns([2.5, 2.5, 2])

        with col_count:
            num_faces = st.radio(
                "Number of Portraits",
                options=[1, 4, 8, 16],
                index=1,
                horizontal=True,
                help="Choose how many faces to synthesize in this batch."
            )

        with col_seed:
            use_random_seed = st.checkbox("Random Seed", value=True)
            if not use_random_seed:
                seed_val = st.number_input("Numerical Seed", min_value=0, max_value=999999, value=42, step=1)
            else:
                seed_val = None

        with col_btn:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            st.markdown('<div class="primary-cta-btn">', unsafe_allow_html=True)
            generate_clicked = st.button("Generate Faces", key="studio_gen_btn", **get_width_kwarg(True))
            st.markdown('</div>', unsafe_allow_html=True)

    # Trigger Generation
    if generate_clicked or should_auto_generate:
        with st.spinner("Synthesizing portraits from latent vectors..."):
            new_faces = generate_faces(model, num_faces=num_faces, seed=seed_val)
            st.session_state["generated_faces"] = new_faces

    # Display Generated Results in Responsive 4-Column Grid
    current_faces = st.session_state.get("generated_faces", [])
    if not current_faces:
        current_faces = load_batch_samples(count=num_faces)
        st.session_state["generated_faces"] = current_faces

    if current_faces:
        st.markdown("<h3 style='margin-top: 2rem; margin-bottom: 1rem;'>Synthesized Portrait Gallery</h3>", unsafe_allow_html=True)
        
        num_cols = 4 if len(current_faces) >= 4 else len(current_faces)
        cols = st.columns(num_cols)

        for idx, img in enumerate(current_faces):
            col_idx = idx % num_cols
            with cols[col_idx]:
                with st.container(border=True):
                    st.image(img, **get_width_kwarg(True))
                    st.markdown(f'<div class="gallery-caption">SYNTHESIS #{idx+1:02d}<br/><span style="font-weight:400; color:var(--text-muted);">DCGAN</span></div>', unsafe_allow_html=True)
                    st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
                    
                    img_bytes = convert_image_to_bytes(img)
                    st.download_button(
                        label="DOWNLOAD PNG",
                        data=img_bytes,
                        file_name=f"synthetic_face_{idx+1:02d}.png",
                        mime="image/png",
                        key=f"dl_single_studio_{idx}",
                        **get_width_kwarg(True)
                    )


def render_gallery():
    """Renders the Generated Gallery Experience with Download All & Inspection."""
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <h2>Generated Gallery</h2>
        <p style="color: var(--text-secondary);">Curated exhibition archive of synthetic portraits generated during this session.</p>
    </div>
    """, unsafe_allow_html=True)

    faces = st.session_state.get("generated_faces", [])
    if not faces:
        faces = load_batch_samples(count=8)

    if not faces:
        st.info("No portraits generated yet. Visit the Generation Studio to create faces.")
        return

    # Download All Action Top Header
    zip_bytes = create_zip_download(faces, prefix="art_gallery_face")
    c1, c2 = st.columns([3, 1.2])
    with c2:
        st.markdown('<div class="primary-cta-btn">', unsafe_allow_html=True)
        st.download_button(
            label="DOWNLOAD ALL PORTRAITS (ZIP)",
            data=zip_bytes,
            file_name="synthetic_portraits_collection.zip",
            mime="application/zip",
            key="dl_all_zip_btn_top",
            **get_width_kwarg(True)
        )
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    # 4-Column Responsive Grid Display
    cols = st.columns(4)
    for idx, img in enumerate(faces):
        with cols[idx % 4]:
            with st.container(border=True):
                st.image(img, **get_width_kwarg(True))
                st.markdown(f'<div class="gallery-caption">PORTRAIT #{idx+1:03d}<br/><span style="font-weight:400; color:var(--text-muted);">DCGAN SYNTHESIS</span></div>', unsafe_allow_html=True)
                st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

                img_bytes = convert_image_to_bytes(img)
                st.download_button(
                    label="DOWNLOAD PNG",
                    data=img_bytes,
                    file_name=f"portrait_{idx+1:03d}.png",
                    mime="image/png",
                    key=f"dl_single_gal_{idx}",
                    **get_width_kwarg(True)
                )

                with st.expander("Inspect Portrait"):
                    st.image(img, **get_width_kwarg(True), caption=f"Resolution: 64x64 RGB • Latent Dim: 128")


def render_about_model():
    """Renders conceptual explanation of GAN architecture."""
    st.markdown("""
    <h2>About the GAN Model</h2>
    <p style="font-size: 1.05rem; line-height: 1.7; color: var(--text-secondary); max-width: 820px;">
        Generative Adversarial Networks (GANs) consist of two neural networks trained simultaneously in a minimax game:
        a <strong>Generator</strong> that creates synthetic images from random noise, and a <strong>Discriminator</strong> 
        that evaluates whether images are authentic human faces or synthetic creations.
    </p>
    """, unsafe_allow_html=True)

    # Visual Flow Diagram
    st.markdown("""
    <div class="pipeline-container">
        <div class="pipeline-node">
            <div class="pipeline-node-title">Random Noise</div>
            <div style="font-size: 0.82rem; color: var(--text-muted); margin-top: 4px; font-weight: 500;">z &sim; N(0, I) &bull; Dim 128</div>
        </div>
        <div class="pipeline-arrow">&rarr;</div>
        <div class="pipeline-node">
            <div class="pipeline-node-title">Generator</div>
            <div style="font-size: 0.82rem; color: var(--text-muted); margin-top: 4px; font-weight: 500;">Conv2DTranspose</div>
        </div>
        <div class="pipeline-arrow">&rarr;</div>
        <div class="pipeline-node">
            <div class="pipeline-node-title">Synthetic Face</div>
            <div style="font-size: 0.82rem; color: var(--text-muted); margin-top: 4px; font-weight: 500;">64 &times; 64 RGB</div>
        </div>
        <div class="pipeline-arrow">&rarr;</div>
        <div class="pipeline-node">
            <div class="pipeline-node-title">Discriminator</div>
            <div style="font-size: 0.82rem; color: var(--text-muted); margin-top: 4px; font-weight: 500;">Real or Fake?</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="background: var(--bg-secondary); border-left: 3px solid var(--accent); padding: 1.5rem 1.8rem; margin-top: 2rem; border-radius: 2px;">
        <p style="font-family: 'Cormorant Garamond', serif; font-size: 1.25rem; font-style: italic; color: var(--text-primary); margin: 0; line-height: 1.5;">
            "The Generator transforms a random latent vector into a synthetic human face. During training, the Generator 
            learns to create images that become increasingly difficult for the Discriminator to distinguish from real faces."
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Developer Profile Card
    st.markdown(f"""
    <div class="editorial-divider"></div>
    <h3>Connect with the Developer</h3>
    <div style="background: var(--bg-card); border: 1px solid var(--border-color); padding: 1.5rem; border-radius: 4px; margin-top: 1rem;">
        <h4 style="font-family: 'Playfair Display', serif; color: var(--text-primary); margin: 0 0 0.2rem 0;">{DEVELOPER_NAME}</h4>
        <p style="color: var(--text-muted); font-size: 0.9rem; margin-bottom: 1rem;">{DEVELOPER_TITLE}</p>
        <div class="social-links-container">
            <a href="{LINKEDIN_URL}" target="_blank" rel="noopener noreferrer">LinkedIn Profile</a> &nbsp;&bull;&nbsp; 
            <a href="{GITHUB_URL}" target="_blank" rel="noopener noreferrer">GitHub Repository</a>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_model_info():
    """Renders Technical Specifications in an editorial layout."""
    st.markdown("""
    <h2>Model Architecture & Technical Specifications</h2>
    <p style="margin-bottom: 2rem; color: var(--text-secondary);">Overview of the deep convolutional generative model hyperparameters and network configuration.</p>
    """, unsafe_allow_html=True)

    specs = [
        ("Model", "DCGAN"),
        ("Image Resolution", "64 × 64"),
        ("Latent Dimension", "100 - 128"),
        ("Generator", "Conv2DTranspose"),
        ("Discriminator", "Conv2D"),
        ("Output", "RGB Image"),
        ("Training", "Adversarial Training"),
        ("Dataset", "CelebA Subset (10,000)"),
    ]

    cols = st.columns(4)
    for idx, (label, val) in enumerate(specs):
        with cols[idx % 4]:
            st.markdown(f"""
            <div class="spec-card" style="margin-bottom: 1.2rem;">
                <div class="spec-label">{label}</div>
                <div class="spec-value">{val}</div>
            </div>
            """, unsafe_allow_html=True)


def render_training_evolution():
    """Renders the Evolution of a Face timeline across training epochs."""
    st.markdown("""
    <h2>Evolution of a Face</h2>
    <p style="margin-bottom: 2rem; color: var(--text-secondary); max-width: 800px;">
        Visualizing how the Generator evolves over training epochs. As adversarial training progresses, the network learns to synthesize increasingly realistic human facial features from initial unformed noise.
    </p>
    """, unsafe_allow_html=True)

    milestones = load_epoch_evolution_images()
    if not milestones:
        st.info("Training evolution snapshots not found in outputs.")
        return

    cols = st.columns(min(4, len(milestones)))
    for idx, (ep, img) in enumerate(milestones):
        with cols[idx % 4]:
            with st.container(border=True):
                st.image(img, **get_width_kwarg(True))
                st.markdown(f'<div class="gallery-caption">Epoch {ep:03d}</div>', unsafe_allow_html=True)
