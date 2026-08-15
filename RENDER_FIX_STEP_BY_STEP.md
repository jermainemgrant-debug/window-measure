# Step-by-Step: Fix Render 502 Error

## Current Problem
Your Render deployment returns **502 Bad Gateway** instead of working properly.

## What We Need to Fix
The most likely cause is **missing environment variable**: `CORS_ALLOWED_ORIGINS`

---

## Step-by-Step Instructions

### Step 1: Go to Render Dashboard

Open: https://dashboard.render.com

You should see your project listed (might be called "window-measure" or "My project")

### Step 2: Click on Your Service

Click on the service name to open it.

### Step 3: Look for These Menus/Buttons

On the page that opens, look **everywhere** for one of these:

**Common locations:**
- **Top navigation tabs** - might say "Environment", "Settings", "Configuration"
- **Left sidebar** - look for gear icon ⚙️ or "Settings"
- **Dropdown menu** - click service name dropdown
- **Three dots** (...) - usually top-right
- **Gear icon** - anywhere on the page

**What you're looking for:**
One of these menu items:
- "Environment" or "Environment Variables"
- "Settings"
- "Configuration"
- "Env Vars"

### Step 4: Once You Find Settings/Environment

You'll see a list of **Environment Variables** (might be empty, or have a few entries).

**Look for:** `CORS_ALLOWED_ORIGINS`

**If you DON'T see it (likely):**
This is the problem! You need to add it.

**If you DO see it:**
Check if the value is `*` - if not, change it to `*`

### Step 5: Add the Environment Variable

Look for a button that says:
- "Add Environment Variable"
- "+ Add Variable"
- "+ New Variable"
- "Add"

Click it.

**Fill in:**
- **Key/Name:** `CORS_ALLOWED_ORIGINS`
- **Value:** `*`

**Click Save** or **Add**

### Step 6: Verify Build & Start Commands

While you're in settings, also check:

**Build Command:** Should be exactly:
```
cd backend && pip install -r requirements.txt
```

**Start Command:** Should be exactly:
```
cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT
```

**Important:** Must say `$PORT` not `8000`

If these are wrong, fix them and save.

### Step 7: Trigger Redeploy

After saving environment variables, Render should automatically redeploy.

**If it doesn't auto-redeploy:**
Look for:
- "Manual Deploy" button
- "Redeploy" button
- "Deploy" dropdown → "Deploy latest commit"

Click it.

### Step 8: Wait for Deployment

Watch for deployment status:
- "Building" → wait (5-10 minutes for first time)
- "Live" → success! Test it
- "Failed" → need to check logs

### Step 9: Test the Fixed Deployment

Once status shows "Live", test in browser:

```
https://window-measure.onrender.com/health
```

**Expected response:**
```json
{"status":"ok"}
```

**If you still get 502:**
- Check if environment variable saved correctly
- Check if Start Command has `$PORT` (not `8000`)
- Try redeploying again

---

## Alternative: Direct URL Access

If you can't find the settings UI, try going directly to the settings URL:

1. Look at your browser address bar when viewing your service
2. It probably looks like: `https://dashboard.render.com/web/srv-XXXXX`
3. Copy the `srv-XXXXX` part (your service ID)
4. Try these URLs directly:

**Environment variables:**
```
https://dashboard.render.com/web/srv-XXXXX/env
```

**Settings:**
```
https://dashboard.render.com/web/srv-XXXXX/settings
```

Replace `srv-XXXXX` with your actual service ID.

---

## Visual Guide: What to Click

Since I can't see your exact interface, here's what to look for:

**Typical Render.com layout:**

```
[Render Dashboard]
┌─────────────────────────────────────────┐
│ My Workspace ▼    Projects   + New      │
├─────────────────────────────────────────┤
│                                         │
│ ┌─────────────────────────────────┐   │
│ │ window-measure          Status  │   │  ← Click this service
│ │ Production            ● Live/502│   │
│ └─────────────────────────────────┘   │
│                                         │
└─────────────────────────────────────────┘

[After clicking service]
┌─────────────────────────────────────────┐
│ window-measure                    ⋮ ... │  ← Click three dots
│                                         │     OR
│ [Events] [Logs] [Settings] [Shell]     │  ← Click Settings tab
│                                         │     OR
│ ┌──────────────┐                       │
│ │ ⚙ Settings   │                       │  ← Click Settings sidebar
│ │ 📊 Metrics    │                       │
│ │ 🔧 Environment│  ← Click Environment  │
│ └──────────────┘                       │
└─────────────────────────────────────────┘
```

---

## Troubleshooting: Can't Find Settings

**If you absolutely cannot find settings/environment variables:**

### Option A: Screenshot Method
1. Take a screenshot of your entire Render page
2. Share it with me
3. I'll circle exactly where to click

### Option B: Try Render Support
- Look for a "Help" or "Support" button
- Usually a ? icon or chat bubble
- Ask: "How do I add environment variables?"

### Option C: Check Render Docs
https://docs.render.com/configure-environment-variables

### Option D: Use ngrok Instead (Quick Backup Plan)
If Render UI is too limited:
1. Download ngrok: https://ngrok.com/download
2. Run: `ngrok http 8000`
3. Get instant HTTPS URL
4. Test your app immediately

See `QUICK_FIX_NGROK.md` for details.

---

## What Each Setting Does

**CORS_ALLOWED_ORIGINS = \***
- Allows your frontend to call your backend API
- Without this, browser blocks requests (CORS error)
- `*` means "allow all origins" (fine for testing)

**Build Command: cd backend && pip install ...**
- Tells Render where to find requirements.txt
- Must `cd backend` first because file is in backend folder

**Start Command: ... --port $PORT**
- Must use `$PORT` variable (Render assigns random port)
- Cannot hardcode 8000 (won't work)
- `--host 0.0.0.0` allows external connections

---

## Success Checklist

- [ ] Found Environment Variables section
- [ ] Added `CORS_ALLOWED_ORIGINS = *`
- [ ] Verified Build Command has `cd backend &&`
- [ ] Verified Start Command has `--port $PORT`
- [ ] Saved changes
- [ ] Triggered redeploy
- [ ] Waited for "Live" status
- [ ] Tested `/health` endpoint → got `{"status":"ok"}`

---

## Next Steps After Fix

Once you get `{"status":"ok"}` from the health endpoint:

1. ✅ Backend is working!
2. Deploy frontend (Static Site on Render)
3. Point frontend to backend URL
4. Test full app with camera
5. Share with test users

See `DEPLOY_FRONTEND_TO_RENDER.md` for next steps.

---

## Need More Help?

**Tell me:**
1. What you see on the screen when you click your service
2. What buttons/tabs/menus are visible
3. Share a screenshot if possible

I'll guide you to the exact location!
