# Deploy window-measure with ngrok (Instant & Free)

## Why ngrok?
- ✅ FREE forever (basic tier)
- ✅ Works in 2 minutes
- ✅ Your servers are ALREADY running
- ✅ HTTPS automatic (camera works on mobile!)
- ✅ No code changes needed
- ⚠️ URL changes when you restart

## Step-by-Step (2 Minutes)

### Step 1: Download ngrok

Go to: https://ngrok.com/download

Click "Download for Windows"

**OR use PowerShell:**
```powershell
# Create ngrok folder
New-Item -ItemType Directory -Path C:\ngrok -Force

# Download
Invoke-WebRequest -Uri "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip" -OutFile "C:\ngrok\ngrok.zip"

# Extract
Expand-Archive -Path C:\ngrok\ngrok.zip -DestinationPath C:\ngrok -Force
```

### Step 2: Run ngrok (2 Terminals)

**Terminal 1 - Backend:**
```powershell
cd C:\ngrok
.\ngrok http 8000
```

You'll see:
```
Session Status    online
Forwarding        https://abc123-45.ngrok-free.app -> http://localhost:8000
```

**COPY THIS HTTPS URL!** (e.g., `https://abc123-45.ngrok-free.app`)

**Terminal 2 - Frontend:**
```powershell
cd C:\ngrok
.\ngrok http 5500
```

You'll see:
```
Forwarding        https://def456-78.ngrok-free.app -> http://localhost:5500
```

**COPY THIS URL TOO!**

### Step 3: Update Frontend API URL

Open: `C:\Users\Xham\Documents\AIOS\projects\window-measure\web\capture.js`

Find line ~10 and change to:
```javascript
const API_BASE = "https://abc123-45.ngrok-free.app";  // YOUR backend ngrok URL
```

Save the file.

### Step 4: Access Your App!

**Frontend URL (share this):**
```
https://def456-78.ngrok-free.app
```

Open this on ANY device - phone, tablet, anywhere in the world!

## ✅ You're Done!

- ✅ Backend exposed via ngrok
- ✅ Frontend exposed via ngrok
- ✅ Both have HTTPS (camera works!)
- ✅ Accessible from anywhere

## 📱 Testing

1. **On your phone:** Open the frontend ngrok URL
2. **Camera access will work** (HTTPS provided by ngrok)
3. **Print marker card** (link in app)
4. **Measure a window!**

## 🎯 Share with Others

Send them the frontend URL:
```
Hey! Check out this window measurement app I built:
https://def456-78.ngrok-free.app

Just print the marker card (link on first screen) and measure any window with your phone camera!
```

## ⚠️ Important Notes

### Free Tier Limitations:
- URL changes each time you restart ngrok
- 40 connections/minute limit
- ngrok banner on pages (small, bottom corner)

### Keeping It Running:
- Keep both PowerShell windows open
- Closing them stops ngrok
- Computer must stay on

### Stopping:
Press `Ctrl+C` in each PowerShell window

## 🚀 Permanent URL (Optional)

**Free permanent URL:** Sign up for ngrok account (free)
- Static domain: `your-name.ngrok.app`

**Paid ($8/month):**
- Custom domain: `measure.myaitech.ai`
- No ngrok branding
- More bandwidth

## 🔄 Alternative: Deploy to Render.com

For a permanent free URL without keeping your computer on:

See: RENDER_DEPLOYMENT.md

## 💡 Pro Tip

Run ngrok on startup (optional):
1. Create shortcut to `ngrok http 8000`
2. Place in: `C:\Users\Xham\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup`
3. Auto-starts with Windows!

---

**You can test your app remotely in 2 minutes with ngrok!**
