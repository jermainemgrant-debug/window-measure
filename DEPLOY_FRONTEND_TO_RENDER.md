# Deploy Frontend to Render.com

**Do this AFTER your backend is live and responding to /health**

---

## Step 1: Verify Backend is Live

Test this URL first:
```
https://window-measure.onrender.com/health
```

Should return:
```json
{"status":"ok"}
```

**If this doesn't work, fix backend first before deploying frontend.**

---

## Step 2: Create Static Site on Render

1. Go to https://dashboard.render.com
2. Click **"New +"** (top right)
3. Select **"Static Site"**

### Connect Repository

**If you already connected GitHub for backend:**
1. Find your repository: **window-measure**
2. Click **"Connect"**

**If this is first time:**
1. Click **"Connect GitHub"**
2. Authorize Render to access your repos
3. Find **window-measure** and click **"Connect"**

---

## Step 3: Configure Static Site

Fill in these fields exactly:

### Basic Settings

**Name:**
```
window-measure-web
```

**Branch:**
```
main
```
(or whatever your default branch is)

**Root Directory:**
```
web
```
⚠️ **Important:** This tells Render to deploy only the `web/` folder

**Build Command:**
```

```
(Leave this **BLANK** - no build needed, it's plain HTML/CSS/JS)

**Publish Directory:**
```
.
```
(Current directory, since Root Directory is already `web/`)

### Advanced Settings (Click "Advanced")

**Environment Variables:**

Click **"Add Environment Variable"**

**Key:**
```
API_BASE
```

**Value:**
```
https://window-measure.onrender.com
```
(Your backend URL - NO trailing slash)

### Other Settings

**Auto-Deploy:**
- ✅ **Yes** (enabled by default - deploys automatically on git push)

**Pull Request Previews:**
- Your choice (not critical)

---

## Step 4: Create Static Site

Click **"Create Static Site"** (bottom of form)

Render will:
1. Clone your repo
2. Navigate to `web/` folder
3. Deploy the HTML/CSS/JS files
4. Give you a URL like: **https://window-measure-web.onrender.com**

**Expected deployment time:** 30-60 seconds (no dependencies to install)

---

## Step 5: Update Frontend to Use Backend

**Option A: Use Environment Variable (Already Set)**

If you added the `API_BASE` environment variable above, you're done!

**Option B: Edit capture.js (If Option A doesn't work)**

1. In your GitHub repo, edit `web/capture.js`
2. Find this line (around line 5):
```javascript
const API_BASE = window.WINDOW_MEASURE_API_BASE || (
  window.location.hostname === "localhost"
    ? "http://localhost:8000"
    : "/api"
);
```

3. Change to:
```javascript
const API_BASE = window.WINDOW_MEASURE_API_BASE || "https://window-measure.onrender.com";
```

4. Commit and push:
```bash
cd C:\Users\Xham\Documents\window-measure-github
git add web/capture.js
git commit -m "Point frontend to deployed backend"
git push
```

Render will auto-deploy the update.

---

## Step 6: Test Full App

### Test 1: Open the Web Interface

Go to: **https://window-measure-web.onrender.com**

You should see:
- "Window Opening Measurement" title
- Instructions screen
- "Continue" button

### Test 2: Print Marker Card

Before testing with camera, you need the ArUco marker:

1. Open: https://window-measure-web.onrender.com/assets/marker-card.html
2. Print the page (Ctrl+P)
3. Use actual size (don't scale to fit)

### Test 3: Full Capture Flow

**On your phone:**

1. Open: https://window-measure-web.onrender.com
2. Click through instructions
3. Select "Rectangular Opening"
4. Take photo:
   - Hold printed marker card CENTERED in the window opening
   - Keep marker visible and square to camera
   - Good lighting, no blur
5. Tap 4 corners of the opening
6. Submit

**Expected result:**
- "Processing..." message
- Then measurement results (width x height in mm)
- Annotated photo showing detected points

**If you get errors, see Troubleshooting below.**

---

## Troubleshooting

### Error: "Failed to fetch" or CORS Error

**Symptoms:**
- Browser console shows: "CORS policy: No 'Access-Control-Allow-Origin' header"
- Or: "Failed to fetch"

**Fix 1: Check Backend CORS**

1. Go to Render dashboard → **window-measure** service (backend)
2. Click **"Environment"** (left sidebar)
3. Check `CORS_ALLOWED_ORIGINS` is set to `*`
4. If missing or wrong, add it:
   - Key: `CORS_ALLOWED_ORIGINS`
   - Value: `*`
5. Click **"Save Changes"**
6. Backend will redeploy

**Fix 2: Check API_BASE URL**

1. On your deployed frontend, open browser console (F12)
2. Type: `window.WINDOW_MEASURE_API_BASE`
3. Should return: `"https://window-measure.onrender.com"` (or whatever your backend URL is)
4. If undefined or wrong, update `capture.js` (see Step 5 above)

### Error: "No marker detected"

**Symptoms:**
- Photo uploads successfully
- Error message: "Could not detect ArUco marker in photo"

**Causes:**
- Marker too small in photo (zoom in closer)
- Marker not printed at actual size (print at 100%, no scaling)
- Marker blurry or poorly lit
- Marker tilted too much (keep square to camera)

**Fix:**
- Retake photo with marker larger in frame
- Ensure good lighting
- Keep camera parallel to marker surface

### Error: "Supabase not configured"

**This is expected if you haven't set up Supabase yet.**

The app will still work for measuring, it just won't save results to database.

**To fully enable (optional):**

See `backend/db/schema.sql` and `backend/.env.example` for Supabase setup.

---

## Your URLs After Deployment

**Frontend (web interface):**
```
https://window-measure-web.onrender.com
```

**Backend (API):**
```
https://window-measure.onrender.com
```

**Health check:**
```
https://window-measure.onrender.com/health
```

**Marker card (for printing):**
```
https://window-measure-web.onrender.com/assets/marker-card.html
```

---

## Updating Your Deployment

**Any time you change code:**

```bash
cd C:\Users\Xham\Documents\window-measure-github
git add .
git commit -m "Your change description"
git push
```

Render will automatically:
- Detect the push
- Rebuild both frontend and backend (if their files changed)
- Deploy updates

**No manual "redeploy" needed** - it's all automatic!

---

## Free Tier Limits

**Static Site (frontend):**
- ✅ Completely free forever
- ✅ No time limits
- ✅ Custom domain supported
- ✅ Auto-SSL (HTTPS)

**Web Service (backend):**
- ✅ Free for 750 hours/month
- ⚠️ Spins down after 15 min of inactivity
- ⚠️ First request after spin-down takes ~30 seconds to wake up
- ⚠️ 512 MB RAM limit

**To avoid spin-down:**
- Upgrade to Starter plan: $7/month
- Or: Use a free uptime monitor (like UptimeRobot) to ping /health every 10 minutes

---

## Next Steps

1. ✅ Test the app yourself (with printed marker)
2. ✅ Test on different devices (phone, tablet)
3. ✅ Share URL with test users
4. ✅ Collect feedback
5. ✅ Iterate based on real usage

**Your app is now live and shareable!**

Share this URL to test: **https://window-measure-web.onrender.com**

---

## Optional: Custom Domain

**Want your own domain? (e.g. measure.yourcompany.com)**

1. Render dashboard → Static Site → Settings
2. Scroll to "Custom Domain"
3. Click "Add Custom Domain"
4. Follow DNS setup instructions
5. Free SSL certificate auto-generated

**Cost:** $0 if you already own a domain, otherwise ~$12/year for domain registration

---

**Ready to deploy? Go to Step 1 and start!**
