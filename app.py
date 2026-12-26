import io
import wave

import numpy as np
import streamlit as st
import whisper


@st.cache_resource
def load_model():
    return whisper.load_model("small", device="cuda")


def read_recording(recording):
    with wave.open(io.BytesIO(recording), "rb") as wav:
        if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (
            1,
            2,
            whisper.audio.SAMPLE_RATE,
        ):
            raise ValueError("Expected a 16 kHz mono WAV recording.")
        frames = wav.readframes(wav.getnframes())

    if not frames:
        raise ValueError("The recording is empty.")
    return np.frombuffer(frames, dtype="<i2").astype(np.float32) / 32768.0


st.title("Voice to Text✨✨✨")
audio = st.audio_input("Record your voice", sample_rate=whisper.audio.SAMPLE_RATE)

if audio is not None and st.button("Transcribe"):
    try:
        with st.spinner("Transcribing..."):
            samples = read_recording(audio.getvalue())
            result = load_model().transcribe(samples, fp16=False)
    except (EOFError, ValueError, wave.Error):
        st.error("Could not read the recording. Try recording it again.")
    except (OSError, RuntimeError) as error:
        st.error(f"Transcription failed. {error}")
    else:
        transcript = result["text"].strip()
        if transcript:
            st.subheader("Transcript")
            st.text(transcript)
        else:
            st.info("No speech was detected. Try another recording.")
