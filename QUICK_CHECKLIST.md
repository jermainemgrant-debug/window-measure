# Quick Render Fix Checklist

## The Fix (5 Minutes)

### ☐ Step 1: Open Render Dashboard
Go to: https://dashboard.render.com

### ☐ Step 2: Click Your Service
Click on "window-measure" or "My project"

### ☐ Step 3: Find Environment Variables
Look for one of these:
- "Environment" tab
- "Settings" → "Environment"
- ⚙️ Gear icon → "Environment Variables"
- Three dots (...) → "Environment"

**Can't find it?** Try this direct URL:
```
https://dashboard.render.com/web/srv-YOUR_SERVICE_ID/env
```
(Replace YOUR_SERVICE_ID with the ID from your URL bar)

### ☐ Step 4: Add Missing Variable
Click "+ Add Environment Variable" or similar button

**Add this:**
- **Key:** `CORS_ALLOWED_ORIGINS`
- **Value:** `*`

Click **Save**

### ☐ Step 5: Wait for Redeploy
Render will automatically redeploy (2-3 minutes)

Watch for status to change to "Live"

### ☐ Step 6: Test It
Open in browser:
```
https://window-measure.onrender.com/health
```

**Expected:** `{"status":"ok"}`

**If you still get 502:** Also check Build & Start commands (see below)

---

## Also Check (If 502 Persists)

### Build Command
Should be exactly:
```
cd backend && pip install -r requirements.txt
```

### Start Command
Should be exactly:
```
cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT
```

**Important:** Must say `$PORT` not `8000`

---

## If You're Stuck

**Option 1:** Take a screenshot of your Render page and share it

**Option 2:** Tell me what tabs/buttons you see

**Option 3:** Use ngrok instead (2-min backup):
```bash
# Download: https://ngrok.com/download
# Run:
ngrok http 8000

# Test the HTTPS URL it gives you
```

---

## Success = This Works:
```
https://window-measure.onrender.com/health
→ {"status":"ok"}
```

Then you're ready for Step 2: Deploy Frontend!
