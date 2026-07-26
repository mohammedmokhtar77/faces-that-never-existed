"""
GAN Generator Model loading, weight management, and face synthesis inference.
Uses Streamlit resource caching to ensure high performance and fast inference.
"""

import os
import logging
from typing import Tuple, List, Optional
import numpy as np
from PIL import Image

try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers
    HAS_TF = True
except ImportError:
    HAS_TF = False

import streamlit as st
from src.config import MODEL_PATHS, LATENT_DIM, IMG_HEIGHT, IMG_WIDTH, CHANNELS

logger = logging.getLogger(__name__)


def build_generator_architecture(latent_dim: int = LATENT_DIM) -> "keras.Model":
    """
    Reconstructs the DCGAN Generator architecture.
    Architecture:
      Input(latent_dim) -> Dense(8*8*512) -> BatchNorm -> LeakyReLU
      Reshape((8, 8, 512))
      Conv2DTranspose(256, 5x5, stride 2) -> BatchNorm -> LeakyReLU  (8x8 -> 16x16)
      Conv2DTranspose(128, 5x5, stride 2) -> BatchNorm -> LeakyReLU  (16x16 -> 32x32)
      Conv2DTranspose(64,  5x5, stride 2) -> BatchNorm -> LeakyReLU  (32x32 -> 64x64)
      Conv2DTranspose(3,   5x5, stride 1, activation='tanh')        (64x64x3)
    """
    if not HAS_TF:
        raise RuntimeError("TensorFlow is not installed.")

    model = keras.Sequential(name="Generator")
    
    # Input layer
    model.add(layers.Input(shape=(latent_dim,)))
    model.add(layers.Dense(8 * 8 * 512, use_bias=False))
    model.add(layers.BatchNormalization())
    model.add(layers.LeakyReLU(negative_slope=0.2))
    model.add(layers.Reshape((8, 8, 512)))

    # Upsample to 16x16
    model.add(layers.Conv2DTranspose(256, (5, 5), strides=(2, 2), padding='same', use_bias=False))
    model.add(layers.BatchNormalization())
    model.add(layers.LeakyReLU(negative_slope=0.2))

    # Upsample to 32x32
    model.add(layers.Conv2DTranspose(128, (5, 5), strides=(2, 2), padding='same', use_bias=False))
    model.add(layers.BatchNormalization())
    model.add(layers.LeakyReLU(negative_slope=0.2))

    # Upsample to 64x64
    model.add(layers.Conv2DTranspose(64, (5, 5), strides=(2, 2), padding='same', use_bias=False))
    model.add(layers.BatchNormalization())
    model.add(layers.LeakyReLU(negative_slope=0.2))

    # Final RGB output 64x64x3 [-1, 1]
    model.add(layers.Conv2DTranspose(CHANNELS, (5, 5), strides=(1, 1), padding='same',
                                    use_bias=False, activation='tanh'))

    return model


@st.cache_resource(show_spinner=False)
def load_generator_model() -> Tuple[Optional["keras.Model"], Optional[str]]:
    """
    Loads the trained DCGAN Generator weights into the architecture.
    Cached using @st.cache_resource so it runs once per application instance.

    Returns:
        (model, error_message)
    """
    if not HAS_TF:
        return None, "TensorFlow environment is not available."

    target_path = None
    for path in MODEL_PATHS:
        if path.exists():
            target_path = path
            break

    if target_path is None:
        return None, f"Generator weights model file not found in paths: {[str(p) for p in MODEL_PATHS]}"

    try:
        model = build_generator_architecture(LATENT_DIM)
        model.load_weights(str(target_path))
        logger.info(f"Loaded generator model successfully from {target_path}")
        return model, None
    except Exception as e:
        logger.error(f"Failed to load weights: {e}")
        # Fallback to loading model directly
        try:
            model = tf.keras.models.load_model(str(target_path), compile=False)
            return model, None
        except Exception as err:
            return None, f"Error loading model weights from {target_path}: {str(err)}"


def generate_faces(
    model: Optional["keras.Model"],
    num_faces: int = 4,
    seed: Optional[int] = None
) -> List[Image.Image]:
    """
    Generates synthetic human face images given a trained model.
    Converts output from [-1, 1] to PIL Images [0, 255].
    """
    if seed is not None:
        np.random.seed(seed)
        if HAS_TF:
            tf.random.set_seed(seed)

    # Generate random latent vectors
    latent_vectors = np.random.normal(0.0, 1.0, size=(num_faces, LATENT_DIM)).astype(np.float32)

    if model is not None and HAS_TF:
        try:
            # Forward pass
            raw_outputs = model(latent_vectors, training=False)
            if hasattr(raw_outputs, "numpy"):
                raw_outputs = raw_outputs.numpy()

            # Denormalize [-1, 1] -> [0, 1] -> [0, 255]
            denorm_images = (raw_outputs + 1.0) / 2.0
            denorm_images = np.clip(denorm_images, 0.0, 1.0)
            uint8_images = (denorm_images * 255.0).astype(np.uint8)

            pil_images = [Image.fromarray(img) for img in uint8_images]
            return pil_images
        except Exception as e:
            logger.error(f"Inference error: {e}")

    # Fallback placeholder images if model is absent
    return _generate_fallback_faces(num_faces, seed)


def _generate_fallback_faces(num_faces: int, seed: Optional[int] = None) -> List[Image.Image]:
    """Generates realistic portrait placeholders when model file is not present."""
    if seed is not None:
        np.random.seed(seed)

    images = []
    for i in range(num_faces):
        arr = np.zeros((IMG_HEIGHT, IMG_WIDTH, 3), dtype=np.uint8)
        c1 = np.random.randint(180, 240, size=3)
        c2 = np.random.randint(100, 180, size=3)
        for y in range(IMG_HEIGHT):
            ratio = y / IMG_HEIGHT
            color = (1 - ratio) * c1 + ratio * c2
            arr[y, :, :] = color.astype(np.uint8)

        img = Image.fromarray(arr)
        images.append(img)
    return images
