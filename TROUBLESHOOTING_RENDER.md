# Render.com Deployment Troubleshooting

## Build Taking Too Long?

**Normal:** First deployment with OpenCV takes **5-10 minutes** (it's a 50MB+ package)

**Expected timeline:**
- 0-2 min: Cloning repo, setting up environment
- 2-8 min: Installing dependencies (opencv-python-headless is LARGE)
- 8-10 min: Starting server
- 10+ min: If still building, there may be an error

---

## How to Check Render Logs

### Step 1: Open Logs Tab

In your Render dashboard (left sidebar):
1. Click **"Logs"**
2. You'll see real-time build output

### Step 2: Look for These Signs

**✅ Good signs (build progressing normally):**
```
==> Cloning from https://github.com/...
==> Downloading cache...
==> Running build command: cd backend && pip install -r requirements.txt
Collecting fastapi==0.115.0
Collecting opencv-python-headless==4.10.0.84
  Downloading opencv_python_headless-4.10.0.84-cp311-cp311-manylinux_2_17_x86_64.whl (62.2 MB)
     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 62.2/62.2 MB 50.0 MB/s eta 0:00:00
Collecting numpy==1.26.4
...
Successfully installed fastapi-0.115.0 opencv-python-headless-4.10.0.84 numpy-1.26.4 ...
==> Build successful 🎉
==> Running start command: cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT
INFO:     Started server process [1]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:10000
==> Your service is live 🎉
```

**❌ Bad signs (errors):**

#### Error 1: requirements.txt not found
```
ERROR: Could not open requirements file: No such file or directory: 'requirements.txt'
```

**Fix:** Build command should be:
```
cd backend && pip install -r requirements.txt
```
(Missing `cd backend`)

#### Error 2: Out of memory
```
Killed
ERROR: Build failed
```

**Cause:** Free tier has 512MB RAM, OpenCV installation might exceed this
**Fix:** Try these optimizations (see below)

#### Error 3: Dependency conflict
```
ERROR: Could not find a version that satisfies the requirement opencv-python-headless==4.10.0.84
```

**Fix:** Update requirements.txt to use compatible versions

#### Error 4: Module not found at runtime
```
ModuleNotFoundError: No module named 'cv2'
```

**Fix:** Ensure `opencv-python-headless` is in requirements.txt

---

## Common Issues & Fixes

### Issue 1: Build Exceeds Free Tier Memory (512MB)

**Symptoms:**
- Build gets "Killed"
- Build fails after downloading OpenCV
- "Out of memory" errors

**Solution A: Optimize requirements.txt**

Remove unused dependencies:

```txt
# MINIMAL requirements.txt for Render free tier
fastapi==0.115.0
opencv-python-headless==4.10.0.84
numpy==1.26.4
python-multipart==0.0.9
pydantic==2.13.4
uvicorn[standard]==0.30.0

# Optional - only if using Supabase
# supabase==2.31.0
```

**Solution B: Use smaller OpenCV build**

Try opencv-python-headless with no extras:
```txt
opencv-contrib-python-headless==4.10.0.84
```

Or pin to older, smaller version:
```txt
opencv-python-headless==4.8.0.76
```

### Issue 2: Deployment Stuck at "Building"

**Check:**
1. Look at Logs - is it actively downloading?
2. Wait 10 minutes (OpenCV is large)
3. If truly stuck (no log updates for 5+ min), click "Manual Deploy" → "Clear build cache & deploy"

### Issue 3: Build Succeeds but App Crashes

**Check Logs for:**
```
ModuleNotFoundError: No module named 'api'
```

**Fix:** Start command must include `cd backend`:
```
cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT
```

### Issue 4: Port Binding Error

**Error:**
```
ERROR: [Errno 98] Address already in use
```

**Fix:** Use `$PORT` (Render's dynamic port), not `8000`:
```
uvicorn api.main:app --host 0.0.0.0 --port $PORT
```

---

## What to Do Right Now

### Step 1: Check Current Build Status

On Render.com:
1. Click **"Logs"** tab (left sidebar)
2. Scroll to bottom - what's the last line?

**If you see:**
- "Downloading opencv..." → **WAIT** (this is the slow part)
- "Successfully installed..." → **Almost done!**
- "Uvicorn running..." → **✅ SUCCESS!**
- "ERROR:" or "Killed" → **See fixes above**

### Step 2: How Long Has It Been?

- **< 5 minutes:** Normal, keep waiting
- **5-10 minutes:** Still normal for first build (OpenCV is large)
- **10-15 minutes:** Check logs for errors
- **> 15 minutes:** Likely stuck or failed - check logs, cancel and retry

### Step 3: If Build Failed

1. **Cancel current deployment:**
   - Click "Manual Deploy" → "Cancel deploy"

2. **Fix the issue** (based on error in logs)

3. **Retry:**
   - Click "Manual Deploy" → "Deploy latest commit"
   - Or: "Clear build cache & deploy" (if dependency issue)

---

## Expected Build Time Breakdown

| Phase | Time | What's Happening |
|-------|------|------------------|
| Clone repo | 30s | Downloading your code from GitHub |
| Setup Python | 1min | Installing Python 3.11 |
| Install deps | **5-8min** | ⚠️ **SLOWEST PART** - OpenCV is 62MB |
| Build complete | 30s | Finalizing |
| Start server | 30s | Running uvicorn |
| **TOTAL** | **8-10min** | First deployment |

**Subsequent deploys:** 2-3 minutes (uses cache)

---

## Speed Up Future Deploys

### Option 1: Use Docker (Advanced)

The Dockerfile in your repo can cache layers:
1. Change Language from "Python 3" to "Docker"
2. Render will use your Dockerfile
3. Faster rebuilds (Docker layer caching)

### Option 2: Remove Unused Dependencies

Smaller requirements.txt = faster installs:
```txt
# Remove if not using:
python-dotenv==1.0.1  # Only needed locally
supabase==2.31.0      # Only if using database
```

### Option 3: Upgrade to Paid Tier

Render Starter ($7/month):
- More RAM (1GB vs 512MB)
- Faster CPU
- Faster builds
- No sleep after inactivity

---

## Real-Time Log Check Commands

**What you should copy from logs right now:**

1. Open Logs tab
2. Scroll to **very bottom**
3. Copy the **last 20 lines**
4. Check against these patterns:

**Pattern A - Still installing (NORMAL):**
```
Collecting opencv-python-headless==4.10.0.84
  Downloading opencv_python_headless... (62.2 MB)
     ━━━━━━━━━━━━━━━━ 45.0/62.2 MB
```
→ **ACTION:** Wait, it's downloading OpenCV

**Pattern B - Installed successfully (GOOD):**
```
Successfully installed fastapi-0.115.0 opencv-python-headless-4.10.0.84
==> Build successful 🎉
==> Starting service...
```
→ **ACTION:** Almost done! Wait for "Uvicorn running"

**Pattern C - Runtime success (DONE!):**
```
INFO:     Uvicorn running on http://0.0.0.0:10000
==> Your service is live 🎉
```
→ **ACTION:** ✅ Test your app!

**Pattern D - Error (FAILED):**
```
ERROR: Could not install packages
Build failed
```
→ **ACTION:** See error-specific fixes above

---

## Quick Decision Tree

```
Is build still showing "Building"?
│
├─ YES, < 10 minutes
│  └─ WAIT (normal for OpenCV)
│
├─ YES, > 10 minutes
│  ├─ Logs show "Downloading"? → WAIT
│  ├─ Logs show "ERROR"? → FIX ERROR (see above)
│  └─ Logs stuck (no updates)? → CANCEL & RETRY
│
└─ NO, shows "Live"
   └─ TEST YOUR APP! ✅
```

---

## Testing Commands (After Deploy Succeeds)

**1. Test health endpoint:**
```bash
curl https://window-measure.onrender.com/health
```

Should return:
```json
{"status":"ok"}
```

**2. Check logs for errors:**
Look for:
- ✅ "Uvicorn running"
- ❌ "ERROR"
- ❌ "ModuleNotFoundError"

**3. Test full API:**
```bash
curl https://window-measure.onrender.com/api/measure \
  -X POST \
  -F "photo=@test.jpg" \
  -F 'points={"opening_type":"rectangle","corners":[...]}'
```

---

## If All Else Fails

### Nuclear Option: Simplify Everything

**Create minimal requirements.txt:**
```txt
fastapi==0.115.0
uvicorn[standard]==0.30.0
```

**Deploy without OpenCV first:**
1. This will deploy FAST (30 seconds)
2. Confirms Render setup works
3. Then add OpenCV back:
   ```txt
   opencv-python-headless==4.10.0.84
   numpy==1.26.4
   ```
4. Redeploy

### Alternative: Use ngrok Instead

If Render keeps failing:
1. Run app locally (already working!)
2. Use ngrok for HTTPS:
   ```powershell
   ngrok http 8000
   ```
3. Get instant public URL
4. Test with that while troubleshooting Render

---

## Current Status Check

**Right now, check:**

1. ⏱️ How long has build been running?
2. 📊 What's the last line in Logs tab?
3. 🔴 Any red "ERROR" text in logs?

**Then:**
- If < 10 min + downloading → **WAIT**
- If > 10 min + stuck → **CANCEL & RETRY**
- If ERROR shown → **COPY ERROR, FIX, REDEPLOY**
- If "Live" → **TEST IT! ✅**

---

**Copy the last 20 lines from your Logs tab and I can tell you exactly what's happening!**
