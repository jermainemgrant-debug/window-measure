# window-measure Deployment Guide

## Quick Deploy to Vercel (Free Tier)

### Prerequisites
1. GitHub account
2. Vercel account (sign up free at vercel.com)
3. Git installed locally

### Step 1: Initialize Git Repository (if not already done)

```bash
cd /c/Users/Xham/Documents/AIOS/projects/window-measure
git init
git add .
git commit -m "Initial commit - window-measure app"
```

### Step 2: Push to GitHub

```bash
# Create a new repository on GitHub (name it "window-measure-demo")
# Then:
git remote add origin https://github.com/YOUR_USERNAME/window-measure-demo.git
git branch -M main
git push -u origin main
```

### Step 3: Deploy to Vercel

1. Go to [vercel.com](https://vercel.com) and sign in
2. Click "Add New" → "Project"
3. Import your `window-measure-demo` repository
4. Vercel will auto-detect the configuration from `vercel.json`
5. Click "Deploy"

**Your app will be live at:** `https://window-measure-demo.vercel.app`

### Step 4: Test the Deployment

1. Open the URL in your mobile browser
2. Print the marker card from the instructions
3. Take a photo of a window/door opening with the marker visible
4. Tap the corners and get measurements!

---

## Alternative: Deploy Without Database (Demo Mode)

The current implementation requires Supabase for image storage. For a quick demo without database setup:

### Option A: Use Vercel Blob Storage (Recommended)

1. In Vercel dashboard, go to your project
2. Navigate to "Storage" tab
3. Create a new Blob store
4. Copy the `BLOB_READ_WRITE_TOKEN`
5. Add to project environment variables:
   ```
   BLOB_READ_WRITE_TOKEN=your_token_here
   ```

### Option B: Return Images as Base64 (No Storage)

For testing only - modify the measure endpoint to return base64-encoded images directly in the JSON response instead of storing them. This works for demos but isn't suitable for production (large response sizes).

See `backend/api/routes/measure_demo.py` for a storage-free version (to be created if needed for testing).

---

## Local Testing

### Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn api.main:app --reload --port 8000
```

### Frontend (Static Server)
```bash
cd web
python -m http.server 5500
```

Open `http://localhost:5500` in your browser.

---

## Environment Variables

For production deployment, set these in Vercel dashboard:

| Variable | Required | Description |
|----------|----------|-------------|
| `CORS_ALLOWED_ORIGINS` | Yes | Comma-separated list of exact production origins |
| `SUPABASE_URL` | No | Supabase project URL (for storage) |
| `SUPABASE_SERVICE_KEY` | No | Supabase service role key |
| `MARKER_SIZE_MM` | No | Default marker size in mm (default: 100) |
| `MAX_UPLOAD_SIZE_MB` | No | Max photo upload size (default: 15) |
| `RATE_LIMIT_MAX_REQUESTS` | No | Measurement requests per client per window (default: 30) |
| `RATE_LIMIT_WINDOW_SECONDS` | No | Rate-limit window in seconds (default: 60) |
| `UPSTASH_REDIS_REST_URL` | No | Upstash Redis REST URL for shared rate limiting |
| `UPSTASH_REDIS_REST_TOKEN` | No | Upstash Redis REST token, deployment secret only |

---

## Troubleshooting

### "Module not found" error on Vercel
- Check that `requirements.txt` is in the project root
- Verify all dependencies are listed
- Try `vercel --prod` to redeploy

### Camera not working on mobile
- Must use HTTPS (Vercel provides this automatically)
- Check browser permissions for camera access
- Try a different browser (Chrome/Safari recommended)

### "Marker not found" error
- Ensure marker card is printed at 100% scale
- Make sure entire marker is visible in photo
- Try better lighting (avoid glare on marker)
- Hold phone level and straight-on to opening

---

## Free Hosting Alternatives

If Vercel doesn't work:

1. **Render.com** - Free tier includes Python web services
2. **Railway.app** - $5/month free credit (no credit card for trial)
3. **Fly.io** - Free tier for small apps
4. **Netlify** - Free for static sites (need separate backend)

All support similar deployment from GitHub.
