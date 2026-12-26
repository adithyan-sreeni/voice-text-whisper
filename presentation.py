import wave

import streamlit as st


STYLE = """
<style>
:root {
    --paper: #ffe76b;
    --panel: #fff5bc;
    --ink: #20202c;
    --purple: #4219ce;
    --red: #d51f32;
}

.stApp { background: var(--paper); color: var(--ink); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"] {
    max-width: 1120px;
    padding-top: 4rem;
    padding-bottom: 3rem;
}

.stApp h1 {
    color: var(--purple);
    font-family: Arial, sans-serif;
    font-size: clamp(2.8rem, 7vw, 5.2rem);
    font-weight: 950;
    letter-spacing: -0.065em;
    line-height: 0.98;
    text-transform: uppercase;
}

.stApp h2, .stApp h3 {
    color: var(--purple);
    font-weight: 800;
    letter-spacing: -0.025em;
    text-transform: uppercase;
}

.stApp p, .stApp label, .stApp [data-testid="stCaptionContainer"] {
    color: var(--ink);
}

[data-testid="stVerticalBlockBorderWrapper"] > div,
[data-testid="stVerticalBlock"][height] {
    border-color: var(--purple);
    border-radius: 0;
}

[data-baseweb="select"] > div {
    border: 1px solid var(--purple);
    border-radius: 0;
    background: var(--panel);
    color: var(--ink);
}

.stButton > button {
    min-height: 3.2rem;
    border: 2px solid var(--red);
    border-radius: 0;
    background: var(--red);
    color: #fff;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    width: 100%;
}

.stButton > button p { color: inherit; }

.stButton > button:hover, .stButton > button:focus-visible {
    background: #ac1025;
    border-color: #ac1025;
    color: #fff;
}

.stButton > button:disabled {
    background: #f1db7d;
    border-color: #9d8b43;
    color: #5e542e;
}

.stTextArea textarea {
    background: var(--panel);
    color: var(--ink);
    border-radius: 0;
    line-height: 1.6;
}

[data-testid="stAudioInput"] {
    background: var(--panel);
    padding: 0.6rem;
    border: 1px solid var(--purple);
}

[data-testid="stAlert"] p {
    color: #fff;
}
"""


def render_page(transcribe, sample_rate, model_vram, languages):
    st.set_page_config(
        page_title="Sound Transcriber",
        page_icon=":studio_microphone:",
        layout="wide",
    )
    st.markdown(STYLE, unsafe_allow_html=True)

    st.title("Whisper Transcriber")
    st.caption("Record audio and turn speech into text in your browser.")

    model_column, language_column = st.columns(2)
    with model_column:
        model_size = st.selectbox(
            "Model",
            options=list(model_vram),
            help="Larger models are more accurate but require more memory.",
        )

    language_items = sorted(languages.items(), key=lambda item: item[1].lower())
    language_options = [("auto", "Detect automatically")] + [
        (code, name.title()) for code, name in language_items
    ]
    language_labels = [label for _code, label in language_options]

    with language_column:
        language_label = st.selectbox("Language", options=language_labels)

    selected_language = next(
        code for code, label in language_options if label == language_label
    )
    language = None if selected_language == "auto" else selected_language

    recording = st.audio_input("Record a clip")

    if recording is None:
        st.info("Record or upload an audio clip to begin.")
        return

    recording_bytes = recording.getvalue()
    st.audio(recording_bytes)

    if st.button("Transcribe", type="primary"):
        with st.spinner("Transcribing..."):
            try:
                result = transcribe(recording_bytes, model_size, language)
            except Exception as error:
                st.error(str(error))
                return

        st.subheader("Transcript")
        st.write(result["text"] or "No speech was detected.")

        count_column, time_column, language_column, device_column = st.columns(4)
        count_column.metric("Words", result["word_count"])
        time_column.metric("Processing", f"{result['processing_time']:.1f} s")
        language_column.metric("Detected language", result["language"])
        device_column.metric("Device", result["device"])
