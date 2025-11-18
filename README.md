# Emotion Detection App (Streamlit + OpenCV + FER + PostgreSQL)

Collect user details, detect face emotions via webcam in real-time, and save results to PostgreSQL.

## Requirements
- Python 3.10+
- PostgreSQL running locally
  - NAME: `kpa_db`
  - USER: `postgres`
  - PASSWORD: `123456789`
  - HOST: `127.0.0.1`
  - PORT: `5432`
- Webcam

## Setup (Windows PowerShell)
```powershell
# From project root
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run
```powershell
streamlit run app.py
```
Then open the URL shown (e.g., `http://localhost:8501`).

## Usage
1. Fill the form: Name, Mobile number, Father name, Address, Bio
2. Click "Open Camera & Detect" to start
3. Click "Stop & Save" to insert the latest detected emotion into DB

## Notes
- Table `emotion_records` is auto-created.
- Camera index is 0 by default; change in `app.py` if needed.
- Env overrides: set `PG_NAME`, `PG_USER`, `PG_PASSWORD`, `PG_HOST`, `PG_PORT` if you change DB settings.
