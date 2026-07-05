# ▼ VideoDrop

A modern, clean video downloader web app built with **Flask + yt-dlp + SQLite**.  
Paste any public video URL → preview it → download as video (MP4) or audio (MP3).

---

## 📁 Project Structure

```
VideoDrop/
├── run.py                  ← Start the server
├── config.py               ← All configuration
├── requirements.txt
├── Dockerfile
├── .env.example
├── videodrop.db            ← SQLite DB (auto-created)
├── downloads/              ← Downloaded files saved here
├── tests/
│   └── test_checklist.md
└── app/
    ├── __init__.py         ← App factory
    ├── models.py           ← Download history model
    ├── routes/
    │   ├── main.py         ← Page routes (/ and /history)
    │   └── api.py          ← REST API routes
    ├── services/
    │   └── downloader.py   ← yt-dlp wrapper + validation
    ├── static/
    │   ├── css/style.css
    │   └── js/app.js
    └── templates/
        ├── base.html
        ├── index.html
        └── history.html
```

---

## 🔑 Default Credentials / Config

No login required. The app runs locally.

---

## ⚙️ VS Code Setup (Step by Step)

### Step 1 — Install Requirements
Make sure these are installed on your system:
- **Python 3.10+** — https://python.org/downloads
- **ffmpeg** — https://ffmpeg.org/download.html  
  *(Required for merging video + audio)*
  - Windows: Download binary, add to PATH
  - Mac: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`

### Step 2 — Open in VS Code
```bash
# Extract the zip, then:
code VideoDrop
```

### Step 3 — Create Virtual Environment
Open the VS Code Terminal (`Ctrl + `` ` ``) and run:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` at the start of your terminal line.

### Step 4 — Install Python Packages
```bash
pip install -r requirements.txt
```

### Step 5 — Configure Environment
```bash
# Copy example env file
cp .env.example .env

# Edit .env if needed (optional — defaults work fine)
```
Open `config.py` — no changes needed for local development.

### Step 6 — Run the App
```bash
python run.py
```

You will see:
```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

### Step 7 — Open in Browser
Visit: **http://localhost:5000**

---

## 🌐 API Endpoints

| Method | Endpoint         | Description                     |
|--------|------------------|---------------------------------|
| GET    | `/`              | Main download page              |
| GET    | `/history`       | Download history page           |
| POST   | `/api/download`  | Download video or audio         |
| POST   | `/api/info`      | Preview metadata (no download)  |
| GET    | `/api/history`   | JSON list of past downloads     |
| DELETE | `/api/history`   | Clear all history               |
| GET    | `/api/health`    | Health check                    |

### POST /api/download — request body
```json
{
  "url": "https://youtube.com/watch?v=...",
  "audio_only": false
}
```

---

## 🐳 Docker Deployment

```bash
# Build
docker build -t videodrop .

# Run
docker run -p 5000:5000 -v $(pwd)/downloads:/app/downloads videodrop

# Open
http://localhost:5000
```

---

## ☁️ Google Cloud Run Deployment

```bash
# 1. Build and push image
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/videodrop

# 2. Deploy
gcloud run deploy videodrop \
  --image gcr.io/YOUR_PROJECT_ID/videodrop \
  --platform managed \
  --allow-unauthenticated \
  --port 5000 \
  --region us-central1 \
  --set-env-vars DEBUG=false,SECRET_KEY=your_secret_here
```

---

## 🔧 Environment Variables

| Variable          | Default      | Description                      |
|-------------------|--------------|----------------------------------|
| `SECRET_KEY`      | dev secret   | Flask secret key                 |
| `DEBUG`           | true         | Enable debug mode                |
| `HOST`            | 0.0.0.0      | Bind address                     |
| `PORT`            | 5000         | Port number                      |
| `DOWNLOAD_DIR`    | downloads    | Where files are saved            |
| `MAX_HISTORY`     | 50           | Max history records in DB        |
| `YT_DLP_COOKIEFILE`| (empty)    | Path to cookies file (optional)  |

---

## 📋 Supported Platforms

YouTube · Instagram · TikTok · Vimeo · Twitter/X · Reddit · Facebook · Dailymotion · SoundCloud · Twitch · and many more via yt-dlp.

---

## ⚠️ Legal Notice

This tool is for **personal, educational use only**.  
Always respect platform terms of service and content creator rights.  
Do not use to download copyrighted material without permission.

---

*Built with Flask · yt-dlp · SQLite · HTML/CSS/JS*
