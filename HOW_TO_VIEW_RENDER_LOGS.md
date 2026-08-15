# How to View Render.com Deployment Logs

## Finding Your Deployment Logs on Render.com

Render.com's interface may vary, but here's how to find your deployment logs:

### Method 1: From the Dashboard

1. Go to https://dashboard.render.com
2. Click on your **"window-measure"** service (or "My project")
3. Look for one of these tabs/sections at the top:
   - **"Events"** tab
   - **"Deploys"** tab
   - **"Console"** or **"Shell"** tab
   - A dropdown that says **"Logs"** or **"View Logs"**
   - Or click directly on the most recent deployment in the list

### Method 2: From the Deployment List

1. On your service page, look for **"Recent Deploys"** or **"Deployments"**
2. Click on the **most recent deployment** (usually at the top)
3. This should show you the build output and startup logs

### Method 3: Look for the Active Deployment

The logs are usually shown automatically when you:
- Click on the service name
- Are viewing an active deployment
- The logs stream live during deployment

---

## What to Look For in the Logs

Once you find the logs, scroll to the **bottom** and look for:

### ✅ Success Pattern (Good)
```
==> Build successful 🎉
==> Starting service...
INFO:     Started server process [1]
INFO:     Uvicorn running on http://0.0.0.0:10000
==> Your service is live 🎉
```

### ❌ Error Pattern 1: Missing requirements.txt
```
ERROR: Could not open requirements file: [Errno 2] No such file or directory: 'requirements.txt'
```
**Fix:** Build command should be: `cd backend && pip install -r requirements.txt`

### ❌ Error Pattern 2: Module Not Found
```
ModuleNotFoundError: No module named 'api'
ERROR: Application startup failed
```
**Fix:** Start command should be: `cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT`

### ❌ Error Pattern 3: Out of Memory
```
Downloading opencv_python_headless-4.10.0.84...
Killed
ERROR: Build failed
```
**Fix:** OpenCV too large for free tier. Need to optimize dependencies or upgrade plan.

### ❌ Error Pattern 4: Port Error
```
ERROR: [Errno 98] Address already in use
```
**Fix:** Start command must use `$PORT` variable, not hardcoded `8000`

### ❌ Error Pattern 5: CORS Error (App starts but 502 on requests)
```
INFO:     Uvicorn running on http://0.0.0.0:10000
INFO:     Application startup complete.
```
But you get **502 Bad Gateway** when accessing the URL.

**Likely cause:** Missing `CORS_ALLOWED_ORIGINS` environment variable

---

## Current Status Based on Our Test

When I tested `https://window-measure.onrender.com/health`, I got:

**Response:** 502 Bad Gateway (HTML error page, not JSON)

**What this means:**
- ✅ Your deployment **built successfully** (no build errors)
- ✅ Render is **routing traffic** to your service
- ❌ Your **app crashed on startup** OR isn't responding properly

**Most likely causes:**
1. Missing environment variable (`CORS_ALLOWED_ORIGINS`)
2. Wrong Start Command (app starting on wrong port)
3. Python import error (module path issue)
4. App crashed immediately after starting

---

## Alternative: Screenshot Method

If you still can't find text logs, here's what to do:

1. **Take a screenshot** of your Render dashboard showing:
   - The service overview page
   - Any visible status messages
   - The recent deployment section
   - Any error badges or warnings

2. **Share the screenshot** so I can see the exact interface you're looking at

3. I'll guide you to the exact location based on what I see

---

## What Information I Need

To diagnose the 502 error, I need to see:

**Either:**
- The last 20-30 lines of your deployment logs (text)

**Or:**
- Screenshot of your Render dashboard showing the deployment status/errors

**This will tell me:**
- Did the build succeed?
- Did uvicorn start?
- What error occurred during startup?
- Is the app running on the correct port?

---

## Quick Check: Your Current Settings

While looking for logs, also verify these settings:

**Environment Variables:**
- Go to your service → **Settings** → **Environment**
- Check if `CORS_ALLOWED_ORIGINS` is set to `*`
- If missing, add it:
  - Key: `CORS_ALLOWED_ORIGINS`
  - Value: `*`
- Click **Save Changes**

**Build & Deploy Settings:**
- Go to **Settings** → scroll to **Build & Deploy**
- Verify:
  - **Build Command:** `cd backend && pip install -r requirements.txt`
  - **Start Command:** `cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT`
- If wrong, fix and click **Save Changes**, then **Manual Deploy**

---

## Next Steps

1. **Find and check your deployment logs** using one of the methods above
2. **Look for error messages** at the bottom of the logs
3. **Share the error text** OR **screenshot** of the logs/dashboard
4. I'll provide the exact fix based on what you find

The 502 error means we're very close - the hard part (building) is done. We just need to fix a configuration issue!
