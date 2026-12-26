# Voice to Text

This app records your voice in a browser and turns it into text. It can also label parts of a conversation as **Speaker 1**, **Speaker 2**, and so on.

You do not need to know Python to use the app. Follow the steps for your computer below.

## What you need

- Python 3.11
- An internet connection for the first installation and model downloads
- A Hugging Face account to enable speaker labels

The app uses Whisper for speech-to-text and Pyannote to identify speaker changes. The first run downloads the selected models and can take a while. The Small Whisper model is selected by default.

## One-time Hugging Face setup for speaker labels

1. Sign in or create an account at [Hugging Face](https://huggingface.co/).
2. Open the [Pyannote Community-1 model page](https://huggingface.co/pyannote/speaker-diarization-community-1).
3. Accept the model access conditions while signed in.
4. Create a **read** access token at [Hugging Face token settings](https://huggingface.co/settings/tokens).

Keep the token private. The app needs the token the first time it downloads the speaker model. If that model is already cached on your computer, the app can load it locally.

## Linux

Open Terminal, go to the folder containing this README, then run:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

For speaker labels, enter your Hugging Face token without showing it on screen:

```bash
read -rsp "Hugging Face read token: " HF_TOKEN
echo
export HF_TOKEN
```

Start the app:

```bash
streamlit run app.py
```

## macOS

Open Terminal and go to the folder containing this README. If the `python3.11` command is not available, install Python 3.11 from [python.org](https://www.python.org/downloads/).

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

For speaker labels, enter your Hugging Face token without showing it on screen:

```bash
read -rsp "Hugging Face read token: " HF_TOKEN
echo
export HF_TOKEN
```

Start the app:

```bash
streamlit run app.py
```

## Windows

Open **PowerShell** and go to the folder containing this README. Install Python 3.11 from [python.org](https://www.python.org/downloads/) if it is not already installed. During installation, enable the option to add Python to PATH.

Create the environment and install the app:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks environment activation, run this once in that PowerShell window, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

For speaker labels, enter your Hugging Face token at a hidden prompt:

```powershell
$secureToken = Read-Host "Hugging Face read token" -AsSecureString
$env:HF_TOKEN = [System.Net.NetworkCredential]::new("", $secureToken).Password
```

Start the app:

```powershell
streamlit run app.py
```

## Open and use the app

After starting Streamlit, open the local address it prints in your browser. It is usually:

```text
http://localhost:8501
```

Choose a Whisper model and language. Keep **Identify multiple speakers** checked to label speakers. Choose the number of people if you know it, or select **Auto detect**. Record a conversation, then select **Transcribe**.

The results include the transcript, word count, processing time, and detected speaker count. Processing time does not include the initial download and loading of models.

## If something goes wrong

- **Speaker access error (403):** Sign in to Hugging Face, accept the Community-1 conditions, and make sure your token belongs to that same account.
- **It says HF_TOKEN is missing:** Set the token in the same Terminal or PowerShell window that starts Streamlit.
- **GPU memory error:** Choose Tiny, Base, or Small. Large models may switch to CPU if there is not enough GPU memory, which can take longer.
- **No speaker labels or one speaker only:** Try a longer recording where each person speaks for a few seconds. Avoid overlapping voices and select the correct speaker count.
- **PowerShell does not recognize `py`:** Reinstall Python 3.11 and enable Add Python to PATH, or open a new PowerShell window.
- **Start over after closing Terminal or PowerShell:** Open a new window, go to the project folder, activate `.venv` again, set `HF_TOKEN` again if the model has not downloaded, and run `streamlit run app.py`.

## Project files

- `app.py` handles recording, transcription, and timing.
- `diarization.py` identifies speaker turns and labels them.
- `presentation.py` displays the app.
- `requirements.txt` lists the Python packages to install.
