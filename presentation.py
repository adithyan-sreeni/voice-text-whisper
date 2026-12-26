import logging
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

.stApp {
    background: var(--paper);
    color: var(--ink);
}

[data-testid="stHeader"] {
    background: transparent;
}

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

[data-testid="stVerticalBlockBorderWrapper"] > div {
    border-color: var(--purple);
    border-radius: 0;
}

[data-testid="stVerticalBlock"][height] {
    border-color: var(--purple);
    border-radius: 0;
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

.stButton > button p {
    color: inherit;
}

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

.stApp hr {
    border-color: var(--purple);
    opacity: 1;
}

[data-baseweb="select"] > div {
    background: var(--panel);
    border: 1px solid var(--purple);
    border-radius: 0;
    color: var(--ink);
}
[data-testid="stMetricValue"] {
    color: var(--purple);
    font-weight: 800;
}
</style>
"""


def render_page(transcribe, sample_rate, model_vram, languages):
    st.set_page_config(page_title="Voice to Text", layout="wide")
    st.markdown(STYLE, unsafe_allow_html=True)

    st.title("Voice to Text")
    st.write("Record your voice and turn it into editable text.")
    st.divider()

    model_column, language_column = st.columns(2)

    with model_column:
        model_size = st.selectbox("Model size", list(model_vram), index=2,
                                  format_func=str.title)
        st.caption(f"Approx. {model_vram[model_size]} GB VRAM; CPU fallback if needed.")

    with language_column:
        language_options = {"Auto detect": None}
        language_options.update({
            name.title(): code
            for code, name in sorted(languages.items(), key=lambda item: item[1])
        })
        language_name = st.selectbox("Language", list(language_options))
        language = language_options[language_name]

    identify_speakers = st.checkbox("Identify multiple speakers", value=True)

    num_speakers = None
    if identify_speakers:
        num_speakers = st.selectbox(
            "Number of speakers", [None, 2, 3, 4, 5, 6, 7, 8], index=1,
            format_func=lambda count: "Auto detect" if count is None else str(count),
            help="Choose the actual number of voices. Use Auto detect if unsure.",
        )

    record_column, transcript_column = st.columns(2, gap="large")

    with record_column:
        with st.container(border=True):
            st.subheader("Record audio")
            audio = st.audio_input(
                "Record your voice",
                sample_rate=sample_rate,
                label_visibility="collapsed",
            )
            submitted = st.button(
                "Transcribe",
                disabled=audio is None,
            )

        recording = audio.getvalue() if audio is not None else None
        request = (recording, model_size, language, identify_speakers, num_speakers)

        if submitted and recording is not None:
            st.session_state.pop("transcription", None)
            try:
                with st.spinner("Transcribing and identifying speakers..." if identify_speakers
                                else "Transcribing..."):
                    result = transcribe(*request)
                    st.session_state["transcription"] = (request, result)
            except (EOFError, ValueError, wave.Error):
                logging.exception("Recording or model configuration failed")
                st.error("Could not read the recording or model settings. Try again.")
            except (ImportError, OSError, RuntimeError) as error:
                logging.exception("Whisper transcription failed")
                st.error(f"Transcription failed. {error}")

    with transcript_column:
        with st.container(border=True):
            st.subheader("Transcript")
            saved = st.session_state.get("transcription")

            if saved is None or saved[0] != request:
                st.caption("Your transcription will appear here.")
            else:
                result = saved[1]
                if result["text"]:
                    st.text_area("Transcription", value=result["text"], height=280,
                                 label_visibility="collapsed")
                else:
                    st.info("No speech was detected. Try another recording.")

                for warning in result.get("warnings", []):
                    st.warning(warning)
                has_count = result["speaker_count"] is not None
                metrics = st.columns(3 if has_count else 2)
                metrics[0].metric("Words", result["word_count"])
                metrics[1].metric("Processing time", f'{result["processing_time"]:.2f} s')
                if has_count:
                    metrics[2].metric("Speakers", result["speaker_count"])
                    if result["text"] and num_speakers and result["speaker_count"] < num_speakers:
                        st.warning(
                            f'Only {result["speaker_count"]} of {num_speakers} speakers '
                            'could be matched to words. Try a longer recording with '
                            'each person speaking separately for several seconds.'
                        )

                st.caption(f'{model_size.title()} · {result["language"]} · Whisper: {result["device"]}')
                st.caption("Processing time excludes initial model loading.")
