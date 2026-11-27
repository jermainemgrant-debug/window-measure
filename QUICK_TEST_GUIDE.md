# window-measure - Quick Test Guide

## Fastest Way to Test (5 minutes)

### Option 1: Local + ngrok (Recommended for Immediate Testing)

**Step 1: Start the Backend** (Terminal 1)
```bash
cd C:\Users\Xham\Documents\AIOS\projects\window-measure\backend

# Install dependencies (first time only)
pip install -r requirements.txt

# Start the API server
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
```

**Step 2: Start the Frontend** (Terminal 2)
```bash
cd C:\Users\Xham\Documents\AIOS\projects\window-measure\web

# Start static file server
python -m http.server 5500
```

**Step 3: Expose to Internet with ngrok** (Terminal 3)
```bash
# Install ngrok first: https://ngrok.com/download (free, no account needed)

# Expose backend
ngrok http 8000
```

This gives you a public URL like: `https://abc123.ngrok.io`

**Step 4: Update Frontend Config**

Open `C:\Users\Xham\Documents\AIOS\projects\window-measure\web\capture.js`

Find line 10 and change:
```javascript
const API_BASE = "https://YOUR_NGROK_URL_HERE";  // e.g. https://abc123.ngrok.io
```

**Step 5: Access on Your Phone**

In Terminal 2, you'll see output like:
```
Serving HTTP on :: port 5500 (http://[::]:5500/) ...
```

Find your computer's local IP:
- Windows: `ipconfig` (look for IPv4 Address, e.g. 192.168.1.100)
- Mac/Linux: `ifconfig` (look for inet, e.g. 192.168.1.100)

On your phone (connected to same WiFi):
1. Open browser
2. Go to: `http://YOUR_IP:5500` (e.g. `http://192.168.1.100:5500`)
3. Follow the instructions to measure a window!

---

## Option 2: All-in-One Local (No Internet Access Needed)

If you just want to test from the same computer:

**Step 1: Start Backend**
```bash
cd C:\Users\Xham\Documents\AIOS\projects\window-measure\backend
pip install -r requirements.txt
uvicorn api.main:app --reload --port 8000
```

**Step 2: Start Frontend**
```bash
cd C:\Users\Xham\Documents\AIOS\projects\window-measure\web
python -m http.server 5500
```

**Step 3: Open in Browser**
```
http://localhost:5500
```

Use your laptop/desktop webcam to test!

---

## Option 3: Replit (Free Online Hosting - No Install)

Replit provides free Python hosting with camera access support.

**Step 1: Create Replit Account**
- Go to [replit.com](https://replit.com)
- Sign up (free)

**Step 2: Upload Project**
1. Create new Repl → "Import from GitHub"
2. Or drag/drop the `window-measure` folder

**Step 3: Configure**

Create `replit.nix` file:
```nix
{ pkgs }: {
  deps = [
    pkgs.python311
    pkgs.opencv4
  ];
}
```

Create `.replit` file:
```toml
run = "cd backend && uvicorn api.main:app --host 0.0.0.0 --port 8000 & cd web && python -m http.server 5500"
language = "python3"
```

**Step 4: Run**
- Click "Run"
- Replit will give you a public URL
- Access from any device!

**Limitations:**
- Supabase storage won't work without env vars configured
- But the CV measurement will work fine
- Results displayed in-app, just not saved to database

---

## Testing Without a Real Window

Don't have a window to test? Use test images!

1. Print the marker card: `web/assets/marker-card.html`
2. Place it on any surface
3. Take a photo with 4 corners visible
4. Or use one of the test images in `backend/tests/` (if they exist)

---

## Quick Test Checklist

- [ ] Backend running on port 8000
- [ ] Frontend running on port 5500
- [ ] Marker card printed at 100% scale
- [ ] Camera permissions enabled (HTTPS required for mobile)
- [ ] Photo shows: entire opening + marker card + all corners
- [ ] Tapped all required points (4 for rectangle, 5 for arch)

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'cv2'"
```bash
pip install opencv-python
```

### "Address already in use" (port 8000 or 5500)
Kill existing process:
```bash
# Windows
taskkill /F /IM python.exe

# Mac/Linux
kill $(lsof -t -i:8000)
```

### Camera not working
- HTTPS required (use ngrok or Replit)
- Check browser permissions
- Try different browser (Chrome recommended)

### "Marker not found"
- Print marker at EXACTLY 100% scale (use the ruler on the card to verify)
- Make sure entire marker visible (all black squares + white border)
- Avoid glare/shadows on marker
- Hold phone straight-on (not angled)

---

## Next Steps After Testing

Once you've verified the app works:

1. **Deploy to Vercel** (see DEPLOYMENT_GUIDE.md)
2. **Set up Supabase** (for production image storage)
3. **Tighten CORS** (remove `*`, add specific domains)
4. **Add rate limiting** (prevent abuse)
5. **Create landing page** (use `/brand-landing-design` skill)

---

## Support

If you get stuck:
- Check logs in terminal for error messages
- Try the test suite: `cd backend && pytest tests/`
- Review README.md for full architecture details

