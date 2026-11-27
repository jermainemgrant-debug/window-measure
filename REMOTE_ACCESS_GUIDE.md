# window-measure - Remote Access Guide

## How to Test From Anywhere (Not on Local Network)

You have 3 main options, ranked by ease:

---

## Option 1: Deploy to Replit (EASIEST - 5 minutes)

**Best for:** Quick remote testing, no local server needed

### Step-by-Step:

1. **Go to [replit.com](https://replit.com) and sign up** (free)

2. **Create New Repl:**
   - Click "Create Repl"
   - Choose "Import from GitHub" OR "Upload folder"
   - Name it: `window-measure-demo`

3. **Upload Your Code:**
   - If not using GitHub, drag the entire `window-measure` folder into Replit

4. **Create Configuration Files:**

   Create `.replit` file:
   ```toml
   run = "cd backend && uvicorn api.main:app --host 0.0.0.0 --port 8000"
   language = "python3"

   [nix]
   channel = "stable-23_11"
   ```

   Create `replit.nix` file:
   ```nix
   { pkgs }: {
     deps = [
       pkgs.python311
       pkgs.python311Packages.pip
       pkgs.opencv4
     ];
   }
   ```

   Create `.replit.web` (in project root):
   ```json
   {
     "run": "cd web && python -m http.server 5500 & cd backend && uvicorn api.main:app --host 0.0.0.0 --port 8000",
     "language": "python3"
   }
   ```

5. **Install Dependencies:**
   In Replit Shell, run:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

6. **Click "Run"**

7. **Get Your URL:**
   - Replit will show a URL like: `https://window-measure-demo.username.repl.co`
   - This URL works from ANYWHERE in the world!
   - HTTPS is automatic (camera will work on mobile!)

**Cost:** FREE forever (with limitations: Repl sleeps after inactivity, wakes on access)

---

## Option 2: ngrok (FASTEST - 2 minutes)

**Best for:** Testing right now with your local servers already running

### Step-by-Step:

1. **Download ngrok:**
   - Go to: https://ngrok.com/download
   - Download Windows version
   - Extract to a folder (e.g., `C:\ngrok`)

2. **Run ngrok** (no account needed for basic use):
   ```bash
   # Open PowerShell or Command Prompt
   cd C:\ngrok

   # Expose your backend (port 8000)
   .\ngrok http 8000
   ```

3. **Get Your URLs:**
   You'll see output like:
   ```
   Forwarding   https://abc123.ngrok-free.app -> http://localhost:8000
   ```

4. **Update Frontend Config:**
   - Copy the HTTPS URL (e.g., `https://abc123.ngrok-free.app`)
   - Open `web/capture.js`
   - Change line 10 to:
   ```javascript
   const API_BASE = "https://abc123.ngrok-free.app";
   ```

5. **Access Your App:**
   - Frontend: Still at http://localhost:5500 (or deploy frontend separately)
   - Or use ngrok for frontend too (separate tunnel on port 5500)

**To expose BOTH backend AND frontend:**

Terminal 1:
```bash
cd C:\ngrok
.\ngrok http 8000
```

Terminal 2:
```bash
cd C:\ngrok
.\ngrok http 5500
```

**Get 2 URLs:**
- Frontend: `https://def456.ngrok-free.app` (share this with users)
- Backend: `https://abc123.ngrok-free.app` (update in capture.js)

**Cost:** FREE (with banner on pages, URL changes each restart)
**Paid:** $8/month for permanent URLs

---

## Option 3: Deploy to Vercel (BEST FOR PRODUCTION - 10 minutes)

**Best for:** Permanent free hosting, professional URL

### Prerequisites:
- GitHub account
- Vercel account (free)

### Step-by-Step:

1. **Create GitHub Repository:**
   ```bash
   cd C:\Users\Xham\Documents\AIOS\projects\window-measure

   git init
   git add .
   git commit -m "Initial commit"

   # Create repo on github.com (name it "window-measure")
   git remote add origin https://github.com/YOUR_USERNAME/window-measure.git
   git branch -M main
   git push -u origin main
   ```

2. **Sign up for Vercel:**
   - Go to [vercel.com](https://vercel.com)
   - Sign up with GitHub

3. **Import Project:**
   - Click "Add New..." → "Project"
   - Select your `window-measure` repository
   - Vercel auto-detects configuration from `vercel.json` (already created!)

4. **Deploy:**
   - Click "Deploy"
   - Wait 2-3 minutes

5. **Get Your URL:**
   - You'll get: `https://window-measure.vercel.app`
   - Or custom domain: `https://yourdomain.com` (if you buy one)

**Limitations:**
- Vercel serverless functions have size limits
- OpenCV might exceed free tier limits (250MB deployment size)
- May need to optimize dependencies

**Cost:** FREE (with Vercel branding)

---

## Option 4: Render.com (FREE ALTERNATIVE TO VERCEL)

**Best for:** Full Python app hosting without serverless limits

### Step-by-Step:

1. **Sign up at [render.com](https://render.com)**

2. **Create New Web Service:**
   - Connect GitHub repo (or upload files)
   - Choose "Python 3"
   - Build Command: `cd backend && pip install -r requirements.txt`
   - Start Command: `cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT`

3. **Deploy:**
   - Render will give you a URL like: `https://window-measure.onrender.com`
   - HTTPS automatic
   - Free tier available (sleeps after 15 min inactivity)

4. **Deploy Frontend Separately:**
   - Create another service for the `web/` folder
   - Type: "Static Site"
   - Build Command: (none needed)
   - Publish Directory: `web`

**Cost:** FREE (with sleep after inactivity)

---

## Quick Comparison Table

| Method | Setup Time | Cost | Persistent URL | HTTPS | Best For |
|--------|------------|------|----------------|-------|----------|
| **Replit** | 5 min | Free | Yes (may sleep) | ✅ | Quick demos |
| **ngrok** | 2 min | Free | No (changes) | ✅ | Instant testing |
| **Vercel** | 10 min | Free | Yes | ✅ | Production (if size OK) |
| **Render** | 10 min | Free | Yes (may sleep) | ✅ | Full Python apps |

---

## My Recommendation: Start with ngrok, Then Replit

**Right Now (Next 5 Minutes):**
1. Download ngrok
2. Run 2 tunnels (ports 8000 and 5500)
3. Share the 5500 URL with yourself via email/WhatsApp
4. Test from your phone anywhere

**Today (Next Hour):**
1. Deploy to Replit for permanent URL
2. Share `https://window-measure-demo.yourname.repl.co` with prospects
3. Keeps working even when your laptop is off

**This Week:**
1. Try Vercel deployment (might hit size limits with OpenCV)
2. If Vercel fails, use Render.com instead
3. Buy custom domain if you want: `measure.myaitech.ai`

---

## Detailed ngrok Instructions (Fastest Start)

Since your servers are ALREADY RUNNING, here's exactly what to do:

### Step 1: Download ngrok (1 minute)
```powershell
# Open PowerShell as Administrator
cd C:\
mkdir ngrok
cd ngrok

# Download (or use browser to download from ngrok.com/download)
Invoke-WebRequest -Uri "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip" -OutFile "ngrok.zip"

# Extract
Expand-Archive ngrok.zip -DestinationPath .
```

### Step 2: Create 2 Tunnels (1 minute)

**Terminal 1 - Backend Tunnel:**
```powershell
cd C:\ngrok
.\ngrok http 8000
```

You'll see:
```
Session Status    online
Forwarding        https://abc123.ngrok-free.app -> http://localhost:8000
```

**Copy this HTTPS URL** (e.g., `https://abc123.ngrok-free.app`)

**Terminal 2 - Frontend Tunnel:**
```powershell
cd C:\ngrok
.\ngrok http 5500
```

You'll see:
```
Forwarding        https://def456.ngrok-free.app -> http://localhost:5500
```

### Step 3: Update Frontend Config (1 minute)

Open: `C:\Users\Xham\Documents\AIOS\projects\window-measure\web\capture.js`

Change line 10 from:
```javascript
const API_BASE = window.WINDOW_MEASURE_API_BASE || (
  window.location.hostname === "localhost"
    ? "http://localhost:8000"
    : "/api"
);
```

To:
```javascript
const API_BASE = "https://abc123.ngrok-free.app";  // Your actual ngrok backend URL
```

### Step 4: Access From Anywhere!

Open on ANY device, ANYWHERE in the world:
```
https://def456.ngrok-free.app
```

**That's it!** You can now test from your phone, another computer, anywhere with internet.

---

## Replit Deployment (For Permanent URL)

Since ngrok URLs change every restart, here's how to get a permanent URL:

### Step 1: Create Replit Account
1. Go to https://replit.com
2. Sign up (free)

### Step 2: Create New Repl
1. Click "Create Repl"
2. Choose "Import from Git"
3. Paste: Your GitHub repo URL (if you have one)
   - OR choose "Upload Folder" and drag `window-measure/`

### Step 3: Configure Replit

Create these files in the root:

**File 1: `.replit`**
```toml
run = "bash start.sh"
language = "python3"

[nix]
channel = "stable-23_11"
```

**File 2: `replit.nix`**
```nix
{ pkgs }: {
  deps = [
    pkgs.python311
    pkgs.opencv4
    pkgs.curl
  ];
}
```

**File 3: `start.sh`** (create this)
```bash
#!/bin/bash
cd backend
pip install -r requirements.txt
uvicorn api.main:app --host 0.0.0.0 --port 8000 &
cd ../web
python -m http.server 5500
```

Make it executable:
```bash
chmod +x start.sh
```

### Step 4: Run

Click the green "Run" button.

You'll get a URL like:
```
https://window-measure.username.repl.co
```

**This URL is permanent!** (As long as your Repl exists)

Share this URL with anyone, test from anywhere.

**Limitations:**
- Free tier: Repl sleeps after 1 hour of inactivity
- First access after sleep takes 30 seconds to wake up
- $7/month for "Always On" (never sleeps)

---

## Environment Variables for Production

When deploying to Vercel/Replit/Render, set these:

```bash
CORS_ALLOWED_ORIGINS=*                          # Or specific domain
MAX_UPLOAD_SIZE_MB=15
MARKER_SIZE_MM=100
```

For Supabase (optional, for production):
```bash
SUPABASE_URL=your_project_url
SUPABASE_SERVICE_KEY=your_service_key
```

---

## Testing Checklist

After deploying via ANY method:

- [ ] Backend `/health` endpoint responds (visit `https://your-backend-url/health`)
- [ ] Frontend loads (visit your frontend URL)
- [ ] Camera access works (HTTPS required)
- [ ] Can upload photo
- [ ] ArUco marker detected
- [ ] Measurements returned
- [ ] Annotated image displayed

---

## Need Help?

**ngrok not working?**
- Check Windows Firewall (may block ngrok)
- Try running as Administrator

**Replit deployment failing?**
- Check Logs tab for errors
- Verify all dependencies in requirements.txt
- Try "Hard Refresh" (delete .replit folder, recreate)

**Camera still not working?**
- MUST use HTTPS (http:// won't work on mobile)
- All options above provide HTTPS automatically
- Check browser console for errors

**Size limits on Vercel?**
- OpenCV is large (~50MB)
- Try Render.com instead (no size limits)
- Or optimize by removing unused OpenCV modules

---

## What I Recommend You Do RIGHT NOW

1. **Download ngrok** (takes 1 minute)
2. **Run 2 terminals** with ngrok on ports 8000 and 5500
3. **Update capture.js** with backend ngrok URL
4. **Open frontend ngrok URL on your phone**
5. **Test the app!**

**After that works:**
- Deploy to Replit for permanent URL
- Share with first prospect
- Get feedback before building landing page

**Total time:** 10 minutes to remote testing!
