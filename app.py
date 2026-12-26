import io
import logging
import time
import wave
from threading import Lock

import numpy as np
import streamlit as st
import torch
import whisper
from whisper.tokenizer import LANGUAGES

from diarization import detect_speakers, label_transcript, load_diarization
from presentation import render_page


MODEL_VRAM = {"tiny": 1, "base": 1, "small": 2, "medium": 5, "large": 10}


@st.cache_resource
def inference_lock():
    # Whisper temporarily attaches attention hooks during decoding.
    return Lock()


def choose_device(model_size):
    if torch.cuda.is_available():
        free_memory, _ = torch.cuda.mem_get_info()
        if free_memory / (1024 ** 3) >= MODEL_VRAM[model_size]:
            return "cuda"
    return "cpu"


def load_model(model_size):
    # Keep just one Whisper model in memory.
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


def transcribe(recording, model_size, language, identify_speakers, num_speakers=None):
    samples = read_recording(recording)
    with inference_lock():
        return process_audio(samples, model_size, language, identify_speakers, num_speakers)


def process_audio(samples, model_size, language, identify_speakers, num_speakers):
    model = load_model(model_size)
    warnings = []
    start = time.perf_counter()
    try:
        result = model.transcribe(
            samples, language=language, fp16=model.device.type == "cuda",
            word_timestamps=identify_speakers, condition_on_previous_text=False,
        )
    except RuntimeError as error:
        if "cannot reshape tensor of 0 elements" not in str(error):
            raise
        logging.exception("Whisper returned an empty tensor. Retrying with a fresh decoder.")
        st.session_state.pop("model", None)
        st.session_state.pop("model_size", None)
        del model
        result = None

    if result is None:
        model = load_model(model_size)
        result = model.transcribe(
            samples, language=language, fp16=False, word_timestamps=False,
            condition_on_previous_text=False, temperature=0, sample_len=192,
        )
        if identify_speakers:
            warnings.append("Whisper retried with segment timing. Speaker changes within a segment may be missed.")

    plain_text = result["text"].strip()
    text = plain_text
    speaker_count = None

    elapsed = time.perf_counter() - start
    if identify_speakers and plain_text:
        try:
            pipeline = load_diarization()
            start = time.perf_counter()
            turns = detect_speakers(samples, whisper.audio.SAMPLE_RATE, pipeline, num_speakers)
            labelled, speaker_count = label_transcript(result["segments"], turns)
            if speaker_count:
                text = labelled
            else:
                warnings.append("No speaker turns matched the transcript. Showing the original text.")
            elapsed += time.perf_counter() - start
        except Exception as error:
            logging.exception("Speaker identification failed")
            warnings.append(
                f"Speaker identification failed ({type(error).__name__}). "
                "Showing the original transcript. See the Streamlit terminal for details."
            )
    elif identify_speakers:
        speaker_count = 0

    return {
        "warnings": warnings,
        "text": text,
        "word_count": len(plain_text.split()),
        "processing_time": elapsed,
        "language": LANGUAGES.get(result.get("language"), "unknown").title(),
        "device": "GPU" if model.device.type == "cuda" else "CPU",
        "speaker_count": speaker_count,
    }


render_page(transcribe, whisper.audio.SAMPLE_RATE, MODEL_VRAM, LANGUAGES)
