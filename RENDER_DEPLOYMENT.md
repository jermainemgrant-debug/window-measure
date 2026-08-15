# Deploy to Render.com (100% FREE)

## Why Render.com?

- ✅ **Completely FREE** - No credit card required
- ✅ **750 hours/month** free tier (plenty for testing)
- ✅ **HTTPS automatic** - Camera works on mobile
- ✅ **Permanent URL** - Never changes
- ✅ **No sleep on free tier** for static sites
- ⚠️ Backend may sleep after 15min inactivity (30s wake time)

**Much better than Replit's new pricing!**

---

## Quick Deploy (10 Minutes)

### Step 1: Sign Up

1. Go to https://render.com
2. Click "Get Started for Free"
3. Sign up with GitHub (recommended) or email

No credit card needed!

### Step 2: Deploy Backend (Python App)

1. **Click "New +"** → "Web Service"

2. **Connect Repository:**
   - If you have GitHub: Connect your repo
   - If not: Choose "Public Git Repository" and paste GitHub URL
   - Or upload via Render's Git

3. **Configure Web Service:**
   ```
   Name: window-measure-backend
   Region: Oregon (US West) or closest to you
   Branch: main
   Runtime: Python 3
   Build Command: cd backend && pip install -r requirements.txt
   Start Command: cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT
   ```

4. **Instance Type:** Free

5. **Environment Variables:**
   - Click "Add Environment Variable"
   - `CORS_ALLOWED_ORIGINS` = `*` (for testing)

6. **Click "Create Web Service"**

Render will:
- Clone your code
- Install dependencies
- Start the backend
- Give you a URL: `https://window-measure-backend.onrender.com`

### Step 3: Deploy Frontend (Static Site)

1. **Click "New +"** → "Static Site"

2. **Same repo** or upload `web/` folder

3. **Configure:**
   ```
   Name: window-measure
   Branch: main
   Build Command: (leave blank)
   Publish Directory: web
   ```

4. **Click "Create Static Site"**

You'll get: `https://window-measure.onrender.com`

### Step 4: Connect Frontend to Backend

**Option A: Update capture.js**

Edit `web/capture.js` line ~10:
```javascript
const API_BASE = "https://window-measure-backend.onrender.com";
```

Push to GitHub, Render auto-redeploys.

**Option B: Environment Variable**

In the Static Site settings:
- Add redirect rule: `/api/* → https://window-measure-backend.onrender.com/api/:splat`

---

## ✅ You're Live!

**Your URLs:**
- **Frontend:** `https://window-measure.onrender.com` (share this!)
- **Backend API:** `https://window-measure-backend.onrender.com`

**Test it:**
1. Open frontend URL on phone
2. Camera access works (HTTPS automatic!)
3. Measure a window!

---

## 📁 Alternative: One-Service Deploy

Deploy both backend + frontend in one service:

### Create `render.yaml` in project root:

```yaml
services:
  - type: web
    name: window-measure
    runtime: python
    plan: free
    buildCommand: cd backend && pip install -r requirements.txt
    startCommand: |
      cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT &
      cd web && python -m http.server 8080
    envVars:
      - key: CORS_ALLOWED_ORIGINS
        value: "*"
```

Then:
1. Push to GitHub
2. Render → "New +" → "Blueprint"
3. Select repo with `render.yaml`
4. Auto-deploys!

---

## 🔧 Troubleshooting

### Backend shows "Service Unavailable"
- Check Logs tab in Render dashboard
- Verify `requirements.txt` includes all dependencies
- Check Start Command is correct

### "Module not found: cv2"
Add to `requirements.txt`:
```
opencv-python-headless==4.10.0.84
```

### CORS errors
In backend environment variables:
```
CORS_ALLOWED_ORIGINS=*
```

Or specific domain:
```
CORS_ALLOWED_ORIGINS=https://window-measure.onrender.com
```

### Backend sleeps (free tier)
- First request after 15min inactivity takes ~30 seconds
- Subsequent requests are instant
- Upgrade to paid ($7/mo) for "Always On"

---

## 💰 Pricing Comparison

| Feature | Render Free | Replit Free | Render Paid |
|---------|-------------|-------------|-------------|
| **Cost** | $0 | $0 ($3 credits) | $7/month |
| **Hours** | 750/month | Limited | Unlimited |
| **Sleep** | 15min inactive | 1hr inactive | Never |
| **Wake Time** | 30 seconds | 30 seconds | N/A |
| **HTTPS** | ✅ | ✅ | ✅ |
| **Custom Domain** | ✅ | ❌ | ✅ |
| **Private Code** | ✅ | ❌ | ✅ |

**Verdict:** Render.com free tier > Replit free tier for this use case

---

## 🚀 Going to Production

### Add Custom Domain

1. Buy domain: `measure.myaitech.ai`
2. In Render dashboard → Settings → Custom Domain
3. Add CNAME record in DNS:
   ```
   measure → window-measure.onrender.com
   ```
4. Render auto-provisions SSL

### Tighten CORS

Update environment variable:
```
CORS_ALLOWED_ORIGINS=https://measure.myaitech.ai
```

### Add Rate Limiting

In `backend/api/main.py`:
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/measure")
@limiter.limit("10/minute")
async def measure(...):
    ...
```

### Monitor Usage

Render dashboard shows:
- CPU usage
- Memory usage
- Request count
- Error logs

---

## 📊 Free Tier Limits

**Render Free Tier:**
- 750 hours/month (31 days = 744 hours, so plenty!)
- 512 MB RAM
- Shared CPU
- Auto-sleep after 15min inactivity
- 100 GB bandwidth/month

**What this means:**
- Perfect for testing + first clients
- Can handle ~10-20 daily users
- Upgrade when you get consistent traffic

---

## 🎯 Deployment Checklist

After deploying:

- [ ] Backend URL responds: `/health` returns `{"status":"ok"}`
- [ ] Frontend loads at static site URL
- [ ] Camera access works on mobile (HTTPS)
- [ ] Can upload photo
- [ ] Marker detected correctly
- [ ] Measurements returned
- [ ] Annotated image displayed

---

## 🔄 Updating Your App

Render auto-deploys when you push to GitHub:

```bash
# Make changes locally
git add .
git commit -m "Update feature X"
git push origin main

# Render automatically rebuilds and deploys!
```

Or manually trigger:
- Render dashboard → Manual Deploy

---

## 💡 Tips

**Speed up cold starts:**
- Use `gunicorn` instead of `uvicorn` for backend
- Reduce dependencies in `requirements.txt`
- Or upgrade to paid tier ($7/mo)

**Monitor uptime:**
- Use UptimeRobot (free) to ping your app every 5 minutes
- Keeps backend warm, prevents sleep

**Optimize images:**
- Render has limited storage on free tier
- Don't store images on filesystem
- Use Supabase Storage (free tier available)

---

**Render.com is the best FREE option for your use case!**

No credit card, permanent URL, HTTPS automatic, and 750 hours/month free.
