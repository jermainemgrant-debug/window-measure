# Deploy window-measure to Replit - Step by Step

## ✅ Configuration Files Created

I've created these files in your `window-measure` folder:
- `.replit` - Replit configuration
- `replit.nix` - System dependencies (Python, OpenCV)
- `start.sh` - Startup script (runs both backend and frontend)

---

## 📤 Step-by-Step Deployment

### Step 1: Go to Replit Dashboard

1. Open https://replit.com in your browser
2. Click "Create Repl" button (top right)

### Step 2: Choose Import Method

You have 2 options:

#### Option A: Upload Folder (EASIEST)
1. Click "Upload Folder" or "Import from…"
2. Select "Upload files"
3. Navigate to: `C:\Users\Xham\Documents\AIOS\projects\window-measure`
4. Select the entire folder
5. Click "Upload"

#### Option B: Import from GitHub (if you pushed to GitHub)
1. Click "Import from GitHub"
2. Paste your repo URL
3. Click "Import from GitHub"

### Step 3: Configure Repl

After upload, Replit will ask:

**Title:** `window-measure-demo`
**Language:** Python
**Template:** (leave default - our `.replit` file will handle it)

Click "Create Repl"

### Step 4: Wait for Environment Setup

Replit will:
- Read `.replit` and `replit.nix` files
- Install Python 3.11
- Install OpenCV
- Set up the environment

This takes 1-2 minutes.

### Step 5: Run the App

1. Click the green "▶ Run" button at the top
2. You'll see the console output:
   ```
   ==========================================
   Starting window-measure app on Replit
   ==========================================
   Installing Python dependencies...
   Starting FastAPI backend on port 8000...
   Starting frontend on port 5500...

   ✅ window-measure is running!
   ==========================================
   ```

### Step 6: Get Your Public URL

Replit will show a preview pane with your app. Look for:

**Webview URL** (top of preview pane):
```
https://window-measure-demo.username.repl.co
```

**This is your permanent public URL!**

### Step 7: Configure CORS (Important!)

Since the backend and frontend are on different ports, we need to allow CORS.

In the Replit Secrets (left sidebar):
1. Click "Secrets" (🔒 icon)
2. Add new secret:
   - Key: `CORS_ALLOWED_ORIGINS`
   - Value: `*` (for testing) or your specific domain

3. Click "Add secret"

### Step 8: Restart

Click "Stop" then "▶ Run" again to apply the CORS setting.

---

## 🧪 Testing Your Deployment

### Test from Desktop:
1. Open your Replit URL: `https://window-measure-demo.yourname.repl.co`
2. You should see the window-measure app
3. Click "Print the marker card"
4. Follow the measurement flow

### Test from Phone:
1. Open the same URL on your phone
2. **Camera access will work!** (HTTPS is automatic on Replit)
3. Test the full flow with a real window

---

## 🔧 Troubleshooting

### Issue: "Port 5500 is in use"

Replit may assign different ports. Update `start.sh`:

```bash
# Instead of fixed port 5500, use Replit's dynamic port
cd ../web
python -m http.server ${PORT:-5500} &
```

### Issue: "Module not found: cv2"

The `replit.nix` file should handle this, but if it fails:

1. Open Shell (bottom of Replit)
2. Run:
   ```bash
   pip install opencv-python-headless
   ```

### Issue: Frontend shows but API calls fail

Check CORS configuration:
1. Ensure `CORS_ALLOWED_ORIGINS=*` is set in Secrets
2. Check console (F12) for CORS errors
3. Verify backend is running: visit `https://your-repl-url.repl.co:8000/health`

### Issue: "App is sleeping"

Free Replit Repls sleep after 1 hour of inactivity:
- First access takes ~30 seconds to wake up
- Upgrade to Replit Core ($7/month) for "Always On"

### Issue: Supabase errors in logs

This is OK for testing! The app works without Supabase:
- Measurements still work
- Results displayed in-app
- Just can't save to database

To fix (optional):
1. Add Secrets:
   - `SUPABASE_URL`: your_project_url
   - `SUPABASE_SERVICE_KEY`: your_service_key

---

## 🎯 Expected URLs

After deployment, you'll have:

**Main App (Frontend):**
```
https://window-measure-demo.yourname.repl.co
```
(Port 5500 is reverse-proxied by Replit)

**Backend API:**
```
https://window-measure-demo.yourname.repl.co:8000
```
or
```
https://window-measure-demo.yourname.repl.co/api
```
(depending on Replit's routing)

**Health Check:**
```
https://window-measure-demo.yourname.repl.co:8000/health
```
Should return: `{"status":"ok"}`

---

## 📱 Share Your App

Once deployed, share the URL:

**Via WhatsApp:**
```
Hey! Check out this window measurement tool I built.
Just open this link on your phone:
https://window-measure-demo.yourname.repl.co

1. Print the marker card (link on first screen)
2. Take a photo of a window with the marker
3. Get instant measurements!

Let me know what you think!
```

**Via Email:**
```
Subject: Test my new window measurement app

Hi,

I've built an AI-powered window measurement tool that works right from your phone's browser - no app install needed.

Try it here: https://window-measure-demo.yourname.repl.co

It uses computer vision to measure windows from photos. Just need to print a simple marker card first.

Would love your feedback!
```

---

## 🚀 Next Steps After Deployment

### Immediate (Test):
- [ ] Test on your desktop
- [ ] Test on your phone
- [ ] Measure a real window
- [ ] Verify measurements are accurate

### Today (Share):
- [ ] Share URL with friend/family for feedback
- [ ] Test with different phone models (Android/iPhone)
- [ ] Try in different lighting conditions

### This Week (First Client):
- [ ] Share with actual window fabrication prospect
- [ ] Collect feedback
- [ ] Refine based on real-world use
- [ ] Create demo video showing it in action

### Next Week (Production):
- [ ] Set up Supabase (if you want to save measurements)
- [ ] Tighten CORS (remove `*`, add specific domain)
- [ ] Buy custom domain (optional): `measure.myaitech.ai`
- [ ] Add analytics (track usage)

---

## 💰 Replit Pricing

**Free Tier (Current):**
- ✅ Unlimited public Repls
- ✅ 500 MB storage
- ✅ 0.5 vCPU, 512 MB RAM
- ⚠️ Sleeps after 1 hour inactivity
- ⚠️ Replit branding on pages

**Replit Core ($7/month):**
- ✅ Always On (no sleep)
- ✅ 2 GB storage
- ✅ 1 vCPU, 1 GB RAM
- ✅ Remove Replit branding
- ✅ Custom domains

**Recommendation:** Start with free tier. Upgrade only if clients complain about 30-second wake time.

---

## 🔄 Updating Your Deployment

When you make changes locally:

1. Edit files locally in `C:\Users\Xham\Documents\AIOS\projects\window-measure`
2. Open your Repl in Replit
3. Re-upload changed files (drag and drop into file tree)
4. Or use Git integration (if connected to GitHub)
5. Click "▶ Run" to restart

---

## 🎉 Success Checklist

After following these steps, you should have:

- ✅ window-measure running on Replit
- ✅ Public HTTPS URL (works on mobile)
- ✅ Camera access working
- ✅ Can test from anywhere in the world
- ✅ Permanent URL to share with prospects

**Your Next Action:** Share the Replit URL with someone and ask them to test it!

---

## 📞 Need Help?

If you get stuck at any step:

1. Check the Replit console logs (bottom pane)
2. Look for error messages
3. Try the Shell tab: run `bash start.sh` manually to see detailed errors
4. Check that all files uploaded correctly (file tree on left)
5. Verify `.replit`, `replit.nix`, and `start.sh` are in the root folder

Common fixes:
- **"Command not found"**: Run `chmod +x start.sh` in Shell
- **"Permission denied"**: Check file uploaded as `start.sh` not `start.sh.txt`
- **"Module errors"**: Re-run pip install: `cd backend && pip install -r requirements.txt`
