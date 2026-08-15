# Quick Fix: Use ngrok for Remote Testing (2 Minutes)

## Why This Works Better Right Now

**Problem:** Render has a 502 error and limited interface to fix it
**Solution:** Your local server works perfectly - just expose it to the internet!

**Benefits:**
- ✅ Works in 2 minutes
- ✅ Your local backend already running and tested
- ✅ Free tier is fine for testing
- ✅ HTTPS enabled (required for mobile camera)
- ✅ No debugging Render's config needed

---

## Step-by-Step Setup (2 Minutes)

### 1. Download ngrok

Go to: https://ngrok.com/download

**Free tier** - no credit card required

Choose Windows version and download.

### 2. Extract ngrok

1. Extract the downloaded `ngrok.zip`
2. You'll get `ngrok.exe`
3. Move it somewhere easy to access (like `C:\Users\Xham\ngrok.exe`)

### 3. Start ngrok

**Open a NEW terminal/command prompt:**

```bash
# Navigate to where you put ngrok.exe
cd C:\Users\Xham

# Start ngrok tunnel to your local backend (already running on port 8000)
ngrok http 8000
```

### 4. Get Your Public URL

ngrok will display something like:

```
ngrok

Session Status                online
Account                       Free (Sign up for more features)
Version                       3.x.x
Region                        United States (us)
Latency                       -
Web Interface                 http://127.0.0.1:4040
Forwarding                    https://abc123def456.ngrok-free.app -> http://localhost:8000

Connections                   ttl     opn     rt1     rt5     p50     p90
                              0       0       0.00    0.00    0.00    0.00
```

**Copy the HTTPS URL** (e.g., `https://abc123def456.ngrok-free.app`)

### 5. Test It

**Test the health endpoint:**

Open in browser:
```
https://abc123def456.ngrok-free.app/health
```

**Expected response:**
```json
{"status":"ok"}
```

✅ **IT WORKS!** Your backend is now accessible from anywhere!

---

## Update Frontend to Use ngrok URL

### Option A: Test with Local Frontend

Your frontend is running at `http://localhost:5500`

1. Open `http://localhost:5500` in browser
2. Open browser console (F12)
3. Run this command:
```javascript
window.WINDOW_MEASURE_API_BASE = "https://abc123def456.ngrok-free.app"
```
4. Now test the app - it will use your ngrok backend

### Option B: Edit capture.js Temporarily

Edit `C:\Users\Xham\Documents\window-measure-github\web\capture.js`

Change line ~5 to:

```javascript
const API_BASE = "https://abc123def456.ngrok-free.app";  // Your ngrok URL
```

Now you can test from the local frontend.

### Option C: Deploy Frontend to Render with ngrok Backend

1. Create Static Site on Render (frontend only)
2. Set environment variable:
   - Key: `API_BASE`
   - Value: `https://abc123def456.ngrok-free.app`
3. You get: `https://window-measure-web.onrender.com` → works with ngrok backend

---

## Test the Full App

### On Desktop

1. Open: `http://localhost:5500` (or your deployed frontend)
2. Click through instructions
3. Select "Rectangular Opening"
4. Take photo with webcam (or upload test image)
5. Tap corners
6. Submit

**Backend processes via ngrok** → **Returns measurements** ✅

### On Phone (Same WiFi)

1. Open: `http://192.168.100.64:5500` (your local IP)
2. Or use deployed frontend: `https://window-measure-web.onrender.com`
3. Use phone camera to take photo with marker
4. Test full flow

---

## Important ngrok Notes

### Free Tier Limits
- ✅ HTTPS enabled
- ✅ Unlimited bandwidth for testing
- ❌ URL changes every time you restart ngrok
- ❌ 40 connections/minute limit (fine for testing)
- ❌ Session expires after 2 hours (just restart)

### Keeping ngrok Running

**The ngrok terminal must stay open:**

```
ngrok http 8000
```

**Don't close this window!** When you close it, the tunnel stops.

**To stop ngrok:**
Press `Ctrl+C` in the ngrok terminal

### Getting a Static URL (Optional Upgrade)

**Free tier:** URL changes every restart (`https://random123.ngrok-free.app`)

**Paid tier ($8/month):** Get a static URL (`https://window-measure.ngrok.app`)

For now, free tier is fine for testing!

---

## Comparison: ngrok vs Render

| Feature | ngrok (Free) | Render (Free) |
|---------|--------------|---------------|
| Setup time | 2 minutes | 10+ minutes |
| Current status | ✅ Works now | ❌ 502 error |
| Requires computer on | Yes | No |
| URL stability | Changes on restart | Permanent |
| Best for | Testing & demos | Production |
| Debugging needed | None | Config issues |

**Recommendation:**
- **Use ngrok now** for immediate testing
- **Fix Render later** for permanent deployment

---

## Full Test Checklist

Once ngrok is running:

- [ ] Test `/health` endpoint → should return `{"status":"ok"}`
- [ ] Test local frontend → should load
- [ ] Test camera capture → should work
- [ ] Test corner tapping → should work
- [ ] Test measurement submission → should return results
- [ ] Test on phone → should work remotely
- [ ] Share ngrok URL with test user → should work for them

---

## When to Use Each Solution

**Use ngrok when:**
- You need to test RIGHT NOW
- You want to demo to someone remotely
- Your computer will be on during testing
- You don't mind URL changing

**Use Render when:**
- You need permanent deployment
- You want 24/7 availability
- You don't want to keep computer running
- You fix the 502 error (environment variable issue)

---

## Next Steps

**Right now:**
1. Download ngrok
2. Run `ngrok http 8000`
3. Copy the HTTPS URL
4. Test `https://your-url.ngrok-free.app/health`
5. If it works, test the full app!

**Later (optional):**
1. Fix Render by adding `CORS_ALLOWED_ORIGINS` environment variable
2. Get permanent deployment URL
3. Deploy frontend to Render too

---

**Your local backend is perfect. Let's just expose it!** 🚀
