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


## Maker Faire project documentation

**Project:** Voice to Text

**Challenge week:** 1


### The problem

People who need a written record of a conversation often have to type it manually or replay the recording many times. This project helps students, makers, and small teams turn spoken conversations into text and see which speaker said each part.

### Demo

Add your own working demo before submitting. Replace these placeholders with real project evidence.

- **Working demo video (60–120 seconds):** https://youtube.com/shorts/jmiwMuHt9Xk?si=XvM_X_QnxunA1VNB
- **Finished app photo:** ![alt text](image.png)
- **Work in progress photo:** 
![alt text](<Screenshot From 2026-12-26 20-13-00.png>)
![alt text](<Screenshot From 2026-12-26 20-14-38.png>)
![alt text](<Screenshot From 2026-12-26 20-15-41.png>)
![alt text](<Screenshot From 2026-12-26 20-16-54.png>)

Show a real recording, the resulting transcript, and speaker labels. Get consent from everyone whose voice or image is included.

### How it works

The app records audio in Streamlit. Whisper turns the audio into words and timestamps. Pyannote estimates which speaker was talking during each timestamp. The app matches the two results and displays speaker labels.

```mermaid
flowchart LR
    A[Microphone recording] --> B[Whisper speech recognition]
    A --> C[Pyannote speaker detection]
    B --> D[Match words to speaker times]
    C --> D
    D --> E[Transcript with speaker labels]
```

### Bill of materials

This is a software-only project. It does not require physical parts.

| Item | Quantity | Cost (₹) | Where to get it |
|---|---:|---:|---|
| Physical parts | 0 | 0 | Not applicable |
| **Total** | | **₹0** | |

### Build steps

1. Install Python 3.11 and follow the setup section for your operating system below.
2. Install the project packages with python -m pip install -r requirements.txt.
3. For speaker labels, accept the Pyannote Community-1 model conditions and set your Hugging Face read token as described below.
4. Start the app with streamlit run app.py.
5. Open the local address shown in the terminal, usually http://localhost:8501.
6. Choose the Whisper model and language. Keep speaker identification enabled and choose the number of speakers, or select automatic detection.
7. Record a conversation and press Transcribe. The app shows the transcript, speaker labels, word count, and processing time.

### Code and files

- app.py handles recording and Whisper transcription.
- diarization.py runs Pyannote speaker detection and adds speaker names.
- presentation.py contains the Streamlit interface and styling.
- requirements.txt lists the packages used by the app.

Repository: [voice-text-whisper](https://github.com/adithyan-sreeni/voice-text-whisper)

**Open-source license:** [Add the license you choose and include its license file in the repository before claiming this checklist item is complete.]

### Proof it works

Add a real demo video and at least three photos before submitting. Include a transcript from a consenting test conversation, or another real example that shows the app running. Do not include private recordings or personal information without permission.

### What we learned

- Speaker labels depend on how clearly and separately people speak. Overlapping voices can be difficult to identify.
- A Hugging Face account must accept the Pyannote model conditions before the first download.
- Larger speech models need more memory and can run more slowly on a CPU.
- Next, we would test with more speakers and noisy rooms, improve transcript editing, and make exports available.

### Credits and AI use

This project uses OpenAI Whisper for speech recognition, Pyannote Audio for speaker diarization, and Streamlit for the web interface. Follow each project's license and terms when distributing the app.

**AI disclosure:** ChatGPT was used to help draft and revise Python code, troubleshoot errors, and prepare project documentation. The maker should review the code, test the app, and verify this description before submission.
