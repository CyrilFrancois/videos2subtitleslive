# 🎬 Video AI Transcriber

A modern Python desktop application that uses **OpenAI Whisper** to automatically generate subtitle files (`.srt`) for your videos.

## ✨ Features

* **Local AI Processing:** Powered by OpenAI Whisper. Everything runs on your machine (no data sent to the cloud).
* **Batch Selection:** Display all videos in a folder with checkboxes to choose which ones to process.
* **Modern UI:** A clean, dark interface built with `CustomTkinter`.
* **Live Logs:** Integrated console showing every step (loading model, transcribing, saving).
* **Real-time Progress:** Dedicated progress bars for each file.
* **Default Language:** Pre-configured for French (`fr`), but supports many more.
* **Auto-Naming:** Saves subtitles as `[VideoName]_[lang].srt`.

---

## 🛠️ Prerequisites

Ensure you have the following installed:

1.  **Python 3.8+**
2.  **FFmpeg:** Required for audio processing.
    * **Windows**: `choco install ffmpeg` or download from [ffmpeg.org](https://ffmpeg.org).
    * **macOS**: `brew install ffmpeg`
    * **Linux**: `sudo apt install ffmpeg`

---

## 🚀 Installation

1.  **Install the required Python libraries**:
    ```bash
    pip install customtkinter openai-whisper torch
    ```
    *Note: If you have an NVIDIA GPU, install the [CUDA version of PyTorch](https://pytorch.org/get-started/locally/) for significantly faster processing.*

---

## 📂 Usage

1.  Place the `videos2transcripts.py` script in your working directory.
2.  Run the script:
    ```bash
    python videos2transcripts.py
    ```
3.  **Select Folder**: By default, it scans the script's current folder. Click "Select Folder" to change it.
4.  **Language**: Choose your target language (default is `fr`).
5.  **Action**: Check the videos you want and click **START TRANSCRIPTION**.
6.  **Done**: Your `.srt` files will appear next to the videos.

---

## ⚙️ Technical Details

* **AI Model**: Uses `whisper.load_model("base")` for a good balance of speed and accuracy.
* **Threading**: The UI remains responsive because transcription runs in the background.
* **Formatting**: Timestamps follow the standard SRT format: `00:00:00,000`.

---

## 🗺️ Roadmap
- [ ] Implement `transcripts2mkv.py` to merge videos and subtitles.
- [ ] Add model size selection (Tiny, Small, Medium, Large).