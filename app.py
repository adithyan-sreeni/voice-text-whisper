import io
import time
import wave

import numpy as np
import streamlit as st
import torch
import whisper
from whisper.tokenizer import LANGUAGES

from presentation import render_page


# Approximate VRAM requirements in GB for the original Whisper models.
MODEL_VRAM = {"tiny": 1, "base": 1, "small": 2, "medium": 5, "large": 10}


def choose_device(model_size):
    if torch.cuda.is_available():
        free_memory, _ = torch.cuda.mem_get_info()
        if free_memory / (1024 ** 3) >= MODEL_VRAM[model_size]:
            return "cuda"
    return "cpu"


def load_model(model_size):
    # Keep just one model in memory to avoid GPU memory buildup.
    if st.session_state.get("model_size") != model_size:
        st.session_state.pop("model", None)
        st.session_state.pop("model_size", None)

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        device = choose_device(model_size)
        st.session_state["model"] = whisper.load_model(model_size, device=device)
        st.session_state["model_size"] = model_size

    return st.session_state["model"]


def read_recording(recording):
    with wave.open(io.BytesIO(recording), "rb") as wav:
        if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (
            1, 2, whisper.audio.SAMPLE_RATE
        ):
            raise ValueError("Expected a 16 kHz mono WAV recording.")

        frames = wav.readframes(wav.getnframes())

    if not frames:
        raise ValueError("The recording is empty.")

    return np.frombuffer(frames, dtype="<i2").astype(np.float32) / 32768.0


def transcribe(recording, model_size, language):
    model = load_model(model_size)

    # Measure processing, excluding model download and loading.
    start = time.perf_counter()
    samples = read_recording(recording)
    result = model.transcribe(
        samples,
        language=language,
        fp16=model.device.type == "cuda",
    )
    elapsed = time.perf_counter() - start

    text = result["text"].strip()

    return {
        "text": text,
        "word_count": len(text.split()),
        "processing_time": elapsed,
        "language": LANGUAGES.get(result.get("language"), "unknown").title(),
        "device": "GPU" if model.device.type == "cuda" else "CPU",
    }


render_page(transcribe, whisper.audio.SAMPLE_RATE, MODEL_VRAM, LANGUAGES)
