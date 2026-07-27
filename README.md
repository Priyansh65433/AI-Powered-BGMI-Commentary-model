# BGMI AI Commentary

> Turn BGMI gameplay into a timed commentary package: text, subtitles, event data, and offline voice audio from a simple local web app.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.10-5C3EE8?logo=opencv&logoColor=white)
![License](https://img.shields.io/badge/license-Add%20a%20license-lightgrey)

## What it does

**BGMI AI Commentary** is a lightweight MVP for esports gameplay analysis. Upload a gameplay video and the app samples frames to identify high-activity moments. It then turns those moments into timestamped commentary, subtitles, downloadable analysis data, and a WAV voice track.

For richer commentary, upload an optional CSV or JSON match log. The app matches the log to visual events so it can include player names, weapons, and actions such as knocks or finishes.

## Highlights

- Upload **MP4, MOV, MKV, AVI, or WebM** gameplay videos
- Detect activity using frame motion, killfeed-region changes, and estimated HUD health pressure
- Generate time-coded commentary text and `.srt` subtitles
- Create an offline `.wav` commentary track with `pyttsx3`
- Merge optional match logs to mention players, weapons, and event types
- Download the generated `TXT`, `SRT`, `JSON`, and `WAV` artifacts
- Train a small local KNN classifier for weapon and throwable HUD recognition
- Run completely on your machine; no API key or cloud service required

## How it works

```mermaid
flowchart LR
    A[Gameplay video] --> B[Frame sampling]
    B --> C[Motion + killfeed + health analysis]
    D[Optional CSV / JSON match log] --> E[Event enrichment]
    C --> E
    E --> F[Commentary generator]
    F --> G[TXT + SRT]
    F --> H[Offline TTS]
    H --> I[WAV audio]
```

## Quick start

### Prerequisites

- Python **3.10 or later**
- A working `pip` installation
- Windows is recommended for the included `run.bat` launcher

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/bgmi-ai-commentary.git
cd bgmi-ai-commentary
```

### 2. Create and activate a virtual environment

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Or, on Windows, double-click `run.bat` after activating the virtual environment.

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

## Using the app

### Analyze a match

1. Choose a BGMI gameplay video.
2. Optionally add a match log to supply player and weapon details.
3. Set the sampling interval. Start with **1 second**; use a lower value for more detail and a higher value for faster processing.
4. Select **Analyze**.
5. Review the generated commentary and download the output files.

### Output files

Every upload receives its own folder in `outputs/<job-id>/`:

| File | Purpose |
| --- | --- |
| `commentary.txt` | Readable time-stamped commentary |
| `commentary.srt` | Subtitle file for video editors and players |
| `commentary.wav` | Offline text-to-speech narration |
| `events.json` | Raw frame signals and detected/enriched events |

## Match-log format

Upload a `.csv` or `.json` file alongside your video to make commentary more specific. The parser accepts common aliases for each field.

| Recommended field | Accepted aliases | Example |
| --- | --- | --- |
| `timestamp_sec` | `time`, `timestamp`, `second` | `83.5` |
| `killer` | `player`, `attacker` | `TeamX_Rush` |
| `victim` | `knocked`, `target` | `Player_07` |
| `weapon` | `gun`, `firearm` | `M416` |
| `action` | `event`, `type` | `knock` |
| `team` | `squad` | `Team X` |

Example CSV:

```csv
timestamp_sec,killer,victim,weapon,action,team
83.5,TeamX_Rush,Player_07,M416,knock,Team X
91.0,TeamX_Rush,Player_07,M416,finish,Team X
```

Example JSON:

```json
{
  "events": [
    {
      "timestamp_sec": 83.5,
      "killer": "TeamX_Rush",
      "victim": "Player_07",
      "weapon": "M416",
      "action": "knock"
    }
  ]
}
```

## Training weapon and throwable recognition

The **Train Model** section can build a basic local classifier from your labelled video clips.

1. Upload a short clip where a weapon or throwable HUD icon is visible.
2. Enter a label, such as `M416`, `AKM`, `Frag Grenade`, `Smoke`, `Stun`, or `Molotov`.
3. Select the correct screen region—usually **Weapon HUD** or **Throwable HUD**.
4. Extract grayscale samples. Repeat this for at least two labels.
5. Add a minimum of three samples per label, then select **Train classifier**.

The trained model is saved locally as:

```text
models/weapon_utility_knn.yml
models/weapon_utility_labels.json
```

For better predictions, collect varied samples across resolutions, skins, HUD layouts, lighting, and matches.

## Project structure

```text
bgmi-ai-commentary/
├── app/
│   ├── main.py          # FastAPI routes and background jobs
│   ├── analyzer.py      # Frame, HUD, and activity analysis
│   ├── commentator.py   # Commentary and subtitle generation
│   ├── metadata.py      # CSV / JSON match-log parsing and merging
│   ├── trainer.py       # Local weapon / utility KNN workflow
│   └── voice.py         # Offline WAV text-to-speech generation
├── static/              # Browser interface assets
├── outputs/             # Generated per-job artifacts (runtime)
├── uploads/             # Uploaded source media (runtime)
├── requirements.txt
└── run.bat
```

## API overview

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/analyze` | Upload a video and optionally a match log |
| `GET` | `/api/jobs/{job_id}` | Check analysis status and results |
| `GET` | `/api/jobs/{job_id}/download/{artifact}` | Download `txt`, `srt`, `json`, or `wav` |
| `GET` | `/api/train/status` | Inspect dataset and model status |
| `POST` | `/api/train/extract` | Extract labelled training samples |
| `POST` | `/api/train/run` | Train the local classifier |

Interactive API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) while the server is running.

## Current limitations

This is an MVP, so its visual signals are heuristic rather than a fully trained esports vision system:

- Killfeed text is not read with OCR yet.
- HUD regions are tuned for a typical layout and may need adjustment for another resolution or HUD configuration.
- The local KNN model needs representative labelled clips before it can recognize weapons/utilities reliably.
- Audio is generated separately; it is not automatically muxed back into the original video.
- Job state is held in memory, so restarting the server clears active-job status.

## Ideas for the next version

- Add killfeed OCR for automatic player-name extraction
- Detect alive count, teams, minimap danger zones, revives, and knocks
- Replace heuristic activity scoring with a trained fight/rotation/loot classifier
- Add neural TTS and optional audio-video muxing
- Persist jobs and artifacts with a database/object storage backend
- Add automated tests and containerized deployment

## Contributing

Contributions are welcome. Please open an issue describing the change you would like to make, then submit a focused pull request with a clear explanation and testing notes.

## License

No license file is currently included. Add a `LICENSE` file before publishing if you want others to reuse, modify, or distribute this project under explicit terms.

---

Built for experimenting with BGMI esports analysis and automated commentary.
