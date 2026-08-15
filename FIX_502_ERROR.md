# Fix 502 Bad Gateway Error on Render.com

## Current Problem

When testing `https://window-measure.onrender.com/health`, we get:
**502 Bad Gateway** (HTML error page instead of JSON `{"status":"ok"}`)

**What this means:**
- ✅ Build succeeded (no compilation errors)
- ✅ Render is routing traffic
- ❌ Your app crashed OR isn't responding on the correct port

---

## The 3 Most Common Causes (And How to Fix Each)

### Fix #1: Missing Environment Variable (MOST LIKELY)

**Problem:** Your app needs `CORS_ALLOWED_ORIGINS` to start properly.

**How to fix in Render dashboard:**

1. Find **"Environment"** section (might be a tab or in Settings)
2. Look for existing environment variables
3. If you DON'T see `CORS_ALLOWED_ORIGINS`, add it:
   - **Key:** `CORS_ALLOWED_ORIGINS`
   - **Value:** `*`
4. Click **Save** or **Add**
5. Render will automatically redeploy

**After adding, wait 2-3 minutes, then test:**
```
https://window-measure.onrender.com/health
```

---

### Fix #2: Wrong Start Command

**Problem:** App might be starting on port 8000 instead of Render's `$PORT`

**How to check and fix:**

1. Find **"Settings"** or **"Build & Deploy"** section
2. Look for **"Start Command"**
3. It should be EXACTLY:
   ```
   cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT
   ```
4. If it says `--port 8000` or anything else, change it to `--port $PORT`
5. Save and redeploy

**Important:** The `$PORT` variable is REQUIRED - Render assigns a random port, you can't hardcode 8000.

---

### Fix #3: Wrong Build Command Path

**Problem:** Render can't find `requirements.txt`

**How to check and fix:**

1. Find **"Build Command"** in Settings
2. It should be:
   ```
   cd backend && pip install -r requirements.txt
   ```
3. If it's missing the `cd backend &&` part, add it
4. Save and redeploy

---

## Stripped-Down Render Interface - Where to Find Settings

Since you have a limited interface, try these locations:

**Option 1: Three dots menu (⋮)**
- Look for **three vertical dots** or **hamburger menu** (☰)
- Click it → **Settings** or **Configure**

**Option 2: Service name dropdown**
- Click on your service name or the down arrow next to it
- Look for **Settings**, **Configuration**, or **Environment**

**Option 3: Right-click context menu**
- Try right-clicking on the service name
- See if there's a Settings option

**Option 4: Bottom of page**
- Scroll down - settings might be at the bottom of the overview page

**Option 5: URL direct access**
Try going directly to:
```
https://dashboard.render.com/web/YOUR_SERVICE_ID/env
```
(Replace YOUR_SERVICE_ID with your actual service ID from the URL)

---

## Quick Fix: Use ngrok Instead

If you can't access Render settings to fix the 502 error, here's a **2-minute alternative** that definitely works:

### Use ngrok for Remote Testing

**Your local server is working perfectly** (we tested it). So let's expose it to the internet:

1. **Download ngrok:** https://ngrok.com/download (free, no credit card)

2. **Extract and run:**
   ```bash
   # Make sure your local backend is running first (it already is)
   # Then run ngrok:
   ngrok http 8000
   ```

3. **You'll get a public URL** like:
   ```
   https://abc123.ngrok.io
   ```

4. **Test it:**
   ```
   https://abc123.ngrok.io/health
   ```

5. **Use this URL** for remote testing on your phone

**Pros:**
- Works in 2 minutes
- Your local server already works
- Free tier is fine for testing
- HTTPS enabled (required for camera)

**Cons:**
- URL changes each time you restart ngrok
- Only works while your computer is on
- Free tier has connection limits

See `DEPLOY_WITH_NGROK.md` for detailed steps.

---

## Alternative: Try Railway.app or Vercel

If Render's stripped-down interface is too limited, you have other free options:

### Railway.app
- $5 free credit (enough for testing)
- Better free-tier interface
- Easier to configure

### Vercel
- Unlimited free deployments
- May need to optimize for serverless
- Great for frontend, trickier for OpenCV backend

---

## What to Do Right Now

**Step 1: Try to find Environment Variables**

Look everywhere in your Render dashboard for:
- "Environment" tab/section
- "Environment Variables"
- "Config Vars"
- "Settings"

**If you find it:**
Add `CORS_ALLOWED_ORIGINS = *` and save.

**If you can't find it:**
Tell me what options you DO see, and I'll guide you.

---

**Step 2: Quick Alternative - Use ngrok**

If you want to test the app RIGHT NOW while we debug Render:

```bash
# In a new terminal (keep local servers running):
ngrok http 8000
```

This gives you an instant HTTPS URL you can test from anywhere.

---

## Screenshot Request

To help you better, can you take a screenshot showing:

1. **The full Render page** you're looking at
2. **Any menu, tabs, or buttons** visible on the page
3. **The URL** in the address bar

Share the screenshot and I'll tell you exactly where to click.

---

## Expected Working Behavior

Once fixed, testing the URL should return:

**Request:**
```
curl https://window-measure.onrender.com/health
```

**Expected Response:**
```json
{"status":"ok"}
```

**Current Response:**
```html
<!DOCTYPE html>
<html>
  <title>502 Bad Gateway</title>
  ...
</html>
```

The fact that we're getting a 502 (not 404 or connection timeout) means:
- ✅ Render is running
- ✅ Your deployment exists
- ✅ Build probably succeeded
- ❌ App startup failed (environment variable or port issue)

We're very close!
