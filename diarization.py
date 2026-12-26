import os
from pathlib import Path

import streamlit as st


@st.cache_resource
def load_diarization():
    from huggingface_hub import try_to_load_from_cache
    from pyannote.audio import Pipeline

    repo = "pyannote/speaker-diarization-community-1"
    config = try_to_load_from_cache(repo, "config.yaml")
    files = ("segmentation/pytorch_model.bin", "embedding/pytorch_model.bin",
             "plda/plda.npz", "plda/xvec_transform.npz")
    if isinstance(config, str) and all((Path(config).parent / f).is_file() for f in files):
        pipeline = Pipeline.from_pretrained(Path(config).parent)
    else:
        pipeline = Pipeline.from_pretrained(repo, token=os.getenv("HF_TOKEN"))
    if pipeline is None:
        raise RuntimeError("Could not load the speaker diarization model.")

    # pyannote runs on CPU by default, keeping VRAM available for Whisper.
    return pipeline


def detect_speakers(samples, sample_rate, pipeline, num_speakers=None):
    import torch

    audio = {
        "uri": "recording",
        "waveform": torch.from_numpy(samples).unsqueeze(0),
        "sample_rate": sample_rate,
    }
    output = pipeline(audio, num_speakers=num_speakers)

    turns = [
        (turn.start, turn.end, speaker)
        for turn, _, speaker in output.exclusive_speaker_diarization.itertracks(
            yield_label=True
        )
    ]
    return sorted(turns)


def find_speaker(start, end, turns):
    best_speaker = None
    best_overlap = 0

    for turn_start, turn_end, speaker in turns:
        overlap = min(end, turn_end) - max(start, turn_start)
        if overlap > best_overlap:
            best_overlap = overlap
            best_speaker = speaker

    # Whisper can place a short word just outside a speech turn.
    if best_speaker is None and turns:
        midpoint = (start + end) / 2
        def distance(turn):
            return max(turn[0] - midpoint, midpoint - turn[1], 0)

        nearest = min(turns, key=distance)
        if distance(nearest) <= 0.3:
            return nearest[2]
    return best_speaker


def label_transcript(segments, turns):
    # Assign human-readable names in order of first appearance.
    names = {}

    lines = []
    current_speaker = None
    current_text = ""

    for segment in segments:
        # Fall back to segment timestamps if word timestamps are unavailable.
        words = segment.get("words") or [{
            "start": segment["start"],
            "end": segment["end"],
            "word": segment["text"],
        }]

        for word in words:
            speaker = find_speaker(word["start"], word["end"], turns)
            if speaker is not None and speaker not in names:
                names[speaker] = f"Speaker {len(names) + 1}"
            name = names.get(speaker, "Unknown speaker")
            if name != current_speaker:
                if current_text.strip():
                    lines.append(f"{current_speaker}: {current_text.strip()}")
                current_speaker = name
                current_text = ""
            current_text += word["word"]

    if current_text.strip():
        lines.append(f"{current_speaker}: {current_text.strip()}")

    return "\n\n".join(lines), len(names)
