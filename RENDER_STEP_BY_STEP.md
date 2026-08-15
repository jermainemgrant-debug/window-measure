# Render.com Deployment - Exact Steps with Screenshots Guide

## Where to Find Each Setting

### Step 1: Sign Up & Dashboard

1. Go to **https://render.com**
2. Click **"Get Started"** (top right)
3. Sign up with:
   - GitHub (recommended - easier deployment)
   - Or email

You'll land on the **Dashboard**

---

### Step 2: Create New Web Service

On the Dashboard, you'll see:

**Click the blue "New +" button** (top right corner)

A dropdown menu appears:
- Web Service ← **Click this one**
- Static Site
- Private Service
- Background Worker
- Cron Job
- PostgreSQL
- Redis

**Select: "Web Service"**

---

### Step 3: Connect Repository

You'll see a page titled **"Create a new Web Service"**

Two options:

#### Option A: Connect GitHub (Easier)
1. Click **"Connect GitHub"** button
2. Authorize Render to access your GitHub
3. Select your `window-measure` repository
4. Click **"Connect"**

#### Option B: Public Git Repository (If no GitHub)
1. Click **"Public Git repository"** tab
2. Paste: `https://github.com/YOUR_USERNAME/window-measure.git`
3. Click **"Continue"**

---

### Step 4: Configure Settings (THE IMPORTANT PART!)

After connecting repo, you'll see a form with these fields:

---

#### Field 1: **Name**
```
┌────────────────────────────────────────┐
│ Name                                    │
│ ┌────────────────────────────────────┐ │
│ │ window-measure-backend             │ │ ← Type this
│ └────────────────────────────────────┘ │
└────────────────────────────────────────┘
```

---

#### Field 2: **Region**
```
┌────────────────────────────────────────┐
│ Region                                  │
│ ┌────────────────────────────────────┐ │
│ │ Oregon (US West) ▼                 │ │ ← Select closest to you
│ └────────────────────────────────────┘ │
└────────────────────────────────────────┘
```

Options: Oregon, Ohio, Frankfurt, Singapore

---

#### Field 3: **Branch**
```
┌────────────────────────────────────────┐
│ Branch                                  │
│ ┌────────────────────────────────────┐ │
│ │ main                               │ │ ← Usually "main" or "master"
│ └────────────────────────────────────┘ │
└────────────────────────────────────────┘
```

---

#### Field 4: **Root Directory**
```
┌────────────────────────────────────────┐
│ Root Directory (optional)               │
│ ┌────────────────────────────────────┐ │
│ │                                    │ │ ← LEAVE BLANK
│ └────────────────────────────────────┘ │
└────────────────────────────────────────┘
```

---

#### Field 5: **Runtime** ⚠️ IMPORTANT
```
┌────────────────────────────────────────┐
│ Runtime                                 │
│ ┌────────────────────────────────────┐ │
│ │ Python 3 ▼                         │ │ ← Select "Python 3"
│ └────────────────────────────────────┘ │
└────────────────────────────────────────┘
```

Click dropdown, select **"Python 3"**

---

#### Field 6: **Build Command** ⚠️ THIS IS THE ONE YOU ASKED ABOUT!
```
┌────────────────────────────────────────┐
│ Build Command                           │
│ ┌────────────────────────────────────┐ │
│ │ cd backend && pip install -r       │ │ ← PASTE THIS EXACT TEXT
│ │ requirements.txt                   │ │
│ └────────────────────────────────────┘ │
└────────────────────────────────────────┘
```

**PASTE EXACTLY:**
```bash
cd backend && pip install -r requirements.txt
```

---

#### Field 7: **Start Command** ⚠️ THIS IS THE OTHER ONE!
```
┌────────────────────────────────────────┐
│ Start Command                           │
│ ┌────────────────────────────────────┐ │
│ │ cd backend && uvicorn api.main:app │ │ ← PASTE THIS EXACT TEXT
│ │ --host 0.0.0.0 --port $PORT        │ │
│ └────────────────────────────────────┘ │
└────────────────────────────────────────┘
```

**PASTE EXACTLY:**
```bash
cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT
```

**IMPORTANT:** Use `$PORT` (with dollar sign), not a specific number!

---

#### Field 8: **Instance Type** ⚠️ SELECT FREE!
```
┌────────────────────────────────────────┐
│ Instance Type                           │
│                                         │
│ ○ Starter Plus  $7/month               │
│ ● Free          $0/month               │ ← SELECT THIS ONE!
│ ○ Starter       $25/month              │
│ ○ Standard      $85/month              │
└────────────────────────────────────────┘
```

**Click the "Free" radio button**

---

#### Field 9: **Advanced (Optional)**

Click **"Advanced"** to expand (optional for now):

You'll see:
- Auto-Deploy (toggle on/off)
- Environment Variables ← We'll add CORS here

**Click "+ Add Environment Variable"**

```
┌─────────────────────────────────────────────┐
│ Key          │ Value                        │
├──────────────┼──────────────────────────────┤
│ CORS_ALLOWED │ *                            │ ← Add this
│ _ORIGINS     │                              │
└─────────────────────────────────────────────┘
```

Key: `CORS_ALLOWED_ORIGINS`
Value: `*`

---

### Step 5: Create Web Service

At the bottom of the page, you'll see a big blue button:

```
┌────────────────────────────────────────┐
│                                         │
│        Create Web Service              │ ← CLICK THIS!
│                                         │
└────────────────────────────────────────┘
```

**Click "Create Web Service"**

---

### Step 6: Wait for Deployment

You'll see a deployment log screen:

```
==> Cloning from https://github.com/...
==> Downloading cache...
==> Running 'cd backend && pip install -r requirements.txt'
Collecting fastapi==0.115.0
Collecting opencv-python-headless==4.10.0.84
...
Successfully installed fastapi-0.115.0 opencv-python-headless-4.10.0.84
==> Running 'cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT'
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:10000
==> Your service is live 🎉
```

This takes 2-5 minutes.

---

### Step 7: Get Your URL

At the top of the page, you'll see:

```
┌────────────────────────────────────────────────────┐
│ window-measure-backend                              │
│ https://window-measure-backend.onrender.com        │ ← THIS IS YOUR URL!
│ Deploy successful • Oct 15, 2024 3:45 PM           │
└────────────────────────────────────────────────────┘
```

**Copy this URL!** This is your permanent backend URL.

---

## Complete Form Summary (Copy-Paste Ready)

Here's everything in one place:

| Field | Value |
|-------|-------|
| **Name** | `window-measure-backend` |
| **Region** | Oregon (US West) |
| **Branch** | `main` |
| **Root Directory** | _(blank)_ |
| **Runtime** | `Python 3` |
| **Build Command** | `cd backend && pip install -r requirements.txt` |
| **Start Command** | `cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT` |
| **Instance Type** | **Free** |
| **Environment Variables** | `CORS_ALLOWED_ORIGINS` = `*` |

---

## Screenshots Location Guide

When you're on Render.com:

1. **Dashboard** → Top right → **"New +"** dropdown
2. Click **"Web Service"**
3. Form appears with all these fields ↑
4. Scroll down to find each field
5. **Build Command** and **Start Command** are in the middle section
6. **Instance Type** (Free selection) is near the bottom
7. Big blue **"Create Web Service"** button at the very bottom

---

## Visual Field Layout

The form looks like this (from top to bottom):

```
┌─────────────────────────────────────┐
│ Create a new Web Service            │
├─────────────────────────────────────┤
│                                     │
│ [Name field]                        │
│ [Region dropdown]                   │
│ [Branch field]                      │
│ [Root Directory field]              │
│                                     │
│ ───────────────────────────────────│
│                                     │
│ [Runtime dropdown] ← Select Python 3│
│                                     │
│ [Build Command field] ← PASTE HERE │
│                                     │
│ [Start Command field] ← PASTE HERE │
│                                     │
│ ───────────────────────────────────│
│                                     │
│ Instance Type:                      │
│ ○ Starter Plus                      │
│ ● Free ← SELECT THIS               │
│ ○ Starter                           │
│                                     │
│ ───────────────────────────────────│
│                                     │
│ [▼ Advanced]                        │
│   Environment Variables             │
│   [+ Add Environment Variable]      │
│                                     │
│ ───────────────────────────────────│
│                                     │
│     [Create Web Service]           │ ← CLICK
│                                     │
└─────────────────────────────────────┘
```

---

## Common Mistakes to Avoid

❌ **Wrong:** Build Command = `pip install -r requirements.txt`
✅ **Right:** Build Command = `cd backend && pip install -r requirements.txt`
(Needs `cd backend` because requirements.txt is in the backend folder!)

❌ **Wrong:** Start Command = `uvicorn api.main:app --port 8000`
✅ **Right:** Start Command = `cd backend && uvicorn api.main:app --host 0.0.0.0 --port $PORT`
(Needs `cd backend` AND must use `$PORT` not `8000`!)

❌ **Wrong:** Instance Type = Starter Plus ($7/month)
✅ **Right:** Instance Type = **Free** ($0/month)

❌ **Wrong:** Runtime = Node
✅ **Right:** Runtime = **Python 3**

---

## After Deployment

### Test Your Backend

Visit: `https://window-measure-backend.onrender.com/health`

You should see:
```json
{"status":"ok"}
```

### Deploy Frontend (Separate Service)

Repeat steps, but use:
- Name: `window-measure`
- Type: **Static Site** (not Web Service)
- Publish Directory: `web`
- Build Command: _(leave blank)_

---

## Still Confused?

If you can't find the fields, here's a troubleshooting checklist:

- [ ] Did you click "New +" in top right corner?
- [ ] Did you select "Web Service" (not Static Site)?
- [ ] Did you connect a repository or paste a Git URL?
- [ ] Are you on the configuration form (shows Name, Region, etc.)?
- [ ] Did you scroll down? Build/Start commands are in the middle
- [ ] Did you select "Python 3" runtime first? (shows Python-specific fields)

---

**The Build Command and Start Command fields appear AFTER you select "Python 3" as the runtime!**

If you don't see them, make sure the **Runtime** dropdown is set to **"Python 3"**.

---

Need more help? Let me know which step you're stuck on!
