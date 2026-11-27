# CLAUDE.md - Window Measure Project Memory & Rules

## Core Paradigm (CRITICAL)
- **Flask + OpenCV + MediaPipe** for real-time window measurement via webcam
- **Supabase backend** for data storage
- **NEVER expose service-role keys** - 2026-07-26 incident: live key pasted into `.env.example`
- **Security scan MANDATORY** before any commit: `bash scripts/scan-secrets.sh`

## Current State (VERIFIED)
```
Tech Stack: Python Flask, OpenCV, MediaPipe Pose Detection
Frontend: Vanilla JS + HTML/CSS
Database: Supabase (PostgreSQL)
Deployment: TBD (local development only)
STATUS: WORKING LOCALLY
```

## Build & Test Commands
```bash
# Activate virtual environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run local server
python app.py

# Access app
http://localhost:5000

# Test measurement capture
# 1. Open browser to localhost:5000
# 2. Allow webcam access
# 3. Stand in T-pose for calibration
# 4. Measure window (point at corners)
```

## Coding Guidelines
- **Python**: Flask framework, type hints preferred
- **Error handling**: Always wrap OpenCV/MediaPipe calls in try/except
- **Security**: NO API keys in code files - use `.env` only
- **Frontend**: Vanilla JavaScript (no framework dependencies)

## Workflow Rules (MANDATORY)
1. **BEFORE writing code**: Present 3-bullet execution plan
2. **AFTER any `.env` change**: Run `bash scripts/scan-secrets.sh`
3. **BEFORE git commit**: Verify no secrets exposed
4. **Test locally**: Open `localhost:5000` and verify webcam works

## Known Issues
1. ❌ **2026-07-26**: Live Supabase service-role key exposed in `.env.example` (FIXED)
2. ⚠️ Webcam access requires HTTPS in production (HTTP works locally only)
3. ⚠️ MediaPipe pose detection can be slow on low-end hardware

## What Actually Works
- ✅ Webcam capture and display
- ✅ MediaPipe pose detection
- ✅ T-pose calibration for reference height
- ✅ Window corner detection
- ✅ Measurement calculation (width × height)
- ✅ Supabase integration for saving measurements

## Security Protocol (CRITICAL)
```bash
# Step 1: Create .env.example with PLACEHOLDERS ONLY
SUPABASE_URL=YOUR-PROJECT-URL-HERE
SUPABASE_SERVICE_KEY=YOUR-SERVICE-KEY-HERE

# Step 2: User creates .env from .env.example
cp .env.example .env
# User edits .env with real keys (NEVER commit this file)

# Step 3: Verify .gitignore covers .env
echo ".env" >> .gitignore

# Step 4: Scan before commit
bash scripts/scan-secrets.sh

# Step 5: Only commit if scan passes
git add .
git commit -m "Description"
```

## Critical Files
- `app.py` - Flask server
- `web/capture.js` - Frontend webcam/measurement logic
- `.env.example` - Template with PLACEHOLDERS only
- `.env` - Real keys (NEVER commit, in .gitignore)
- `requirements.txt` - Python dependencies

## Testing Protocol
```bash
# Step 1: Start server
python app.py

# Step 2: Open browser
http://localhost:5000

# Step 3: Test flow
1. Click "Start Webcam"
2. Allow webcam access
3. Stand in T-pose (arms horizontal)
4. Click "Calibrate"
5. Point at window corners
6. Verify measurement displayed
7. Save to database

# Step 4: Verify database save
# Check Supabase dashboard for new record
```

## Deployment Notes
- **Local**: Works on HTTP (localhost:5000)
- **Production**: Requires HTTPS for webcam access (browser security policy)
- **Options**: Render, Railway, Vercel (needs HTTPS setup)

## Absolute Rules
- **NEVER write real API keys to any file except .env**
- **ALWAYS scan for secrets before commit**
- **NEVER create .env directly** - always start from .env.example
- **TEST webcam locally before deploying**

## User Trust Status
**INCIDENT LOGGED**: 2026-07-26 Supabase key exposure
**Recovery**: Security scan script created, .env.example sanitized
**Current**: No known security issues (verified 2026-08-21)
