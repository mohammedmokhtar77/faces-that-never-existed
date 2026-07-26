"""
Configuration settings for Realistic Human Face Generation Streamlit Application.
Defines model parameters, file paths, developer profile, and dark gallery aesthetic tokens.
"""

from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
GAN_RESULTS_DIR = BASE_DIR / "gan_results"
OUTPUTS_DIR = BASE_DIR / "outputs"

MODEL_PATHS = [
    MODELS_DIR / "generator_final.h5",
    GAN_RESULTS_DIR / "generator_final.h5",
]

# GAN Model Specifications
LATENT_DIM = 128
IMG_HEIGHT = 64
IMG_WIDTH = 64
CHANNELS = 3

# Pre-generated / Training output paths
EPOCH_FACES_DIR = GAN_RESULTS_DIR / "generated_faces"
BATCH_FACES_DIR = GAN_RESULTS_DIR / "batch_faces"
FINAL_FACES_PATH = GAN_RESULTS_DIR / "final_faces.png"
TRAINING_HISTORY_PATH = GAN_RESULTS_DIR / "training_history.png"

# Developer & Project Metadata
DEVELOPER_NAME = "Mohammed Mokhtar"
DEVELOPER_TITLE = "AI Engineer & Data Scientist"
LINKEDIN_URL = "https://www.linkedin.com/in/mohammed-mokhtar-26668432b/"
GITHUB_URL = "https://github.com/mohammedmokhtar77"

# Premium Dark Editorial Color Palette Tokens
PALETTE = {
    "bg_main": "#0B0B0B",        # Ultra Deep Dark Canvas
    "bg_secondary": "#111111",   # Dark Studio Panel / Sidebar
    "bg_card": "#151515",        # Dark Card Container
    "bg_card_hover": "#1D1D1D",  # Subtle Hover State
    "border": "#242424",         # Fine Dark Border
    "border_hover": "#3D3D3D",   # Hover Border
    "text_primary": "#F5F5F5",   # High Contrast Pure Light
    "text_secondary": "#B5B5B5", # Soft Grey Secondary
    "text_muted": "#777777",     # Warm Muted Grey
    "accent": "#FF5A5F",         # Warm Coral Accent
    "accent_hover": "#FF7377",   # Bright Coral Hover
    "accent_subtle": "rgba(255, 90, 95, 0.12)", # Accent Background Glow
}

# Key Epoch Milestones for Evolution Timeline
EPOCH_MILESTONES = [1, 5, 10, 20, 50, 100, 150, 200]
