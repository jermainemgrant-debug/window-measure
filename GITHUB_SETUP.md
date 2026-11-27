# Push window-measure to GitHub - Step by Step

## The Issue

window-measure is currently inside your main AIOS repository. To deploy it separately to Render.com, we need to:
1. Create a new GitHub repository for window-measure
2. Copy window-measure files to a new folder
3. Push to its own repo

---

## Option 1: Create New Repo on GitHub (Web UI - EASIEST)

### Step 1: Create Repository on GitHub

1. Go to **https://github.com**
2. Click the **"+"** icon (top right) → **"New repository"**
3. Fill in:
   - **Repository name:** `window-measure`
   - **Description:** `AI-powered window measurement app using computer vision`
   - **Visibility:** ✅ **Public** (required for Render.com free tier)
   - **Initialize:** ❌ Don't check any boxes (we already have files)
4. Click **"Create repository"**

### Step 2: Copy window-measure to New Folder

**In PowerShell or Command Prompt:**

```powershell
# Create a new folder outside AIOS
cd C:\Users\Xham\Documents
mkdir window-measure-deploy
cd window-measure-deploy

# Copy all window-measure files here
Copy-Item -Path "C:\Users\Xham\Documents\AIOS\projects\window-measure\*" -Destination . -Recurse

# Initialize git
git init
git add .
git commit -m "Initial commit - window-measure app"
```

### Step 3: Push to GitHub

GitHub will show you commands like this after creating the repo:

```bash
git remote add origin https://github.com/YOUR_USERNAME/window-measure.git
git branch -M main
git push -u origin main
```

**Replace `YOUR_USERNAME` with your actual GitHub username!**

Example:
```bash
git remote add origin https://github.com/xham/window-measure.git
git branch -M main
git push -u origin main
```

---

## Option 2: Use GitHub CLI (Faster if you have it installed)

```bash
# In the new folder
cd C:\Users\Xham\Documents\window-measure-deploy

# Create repo and push in one command
gh repo create window-measure --public --source=. --push
```

---

## Option 3: Quick Script (I'll create it for you)

I can create a script that does all of this automatically. See below.

---

## After Pushing to GitHub

Once your repository is on GitHub:

1. **Verify it's there:**
   - Go to https://github.com/YOUR_USERNAME/window-measure
   - You should see all your files

2. **Now you can deploy to Render.com:**
   - Go to https://render.com
   - New + → Web Service
   - Connect your `window-measure` repository
   - Fill in the fields (see RENDER_STEP_BY_STEP.md)
   - Click "Create Web Service"

---

## Important Files for Deployment

Make sure these files are in the root of your repo:

✅ `backend/` folder
✅ `web/` folder
✅ `backend/requirements.txt`
✅ `backend/api/main.py`
✅ `.gitignore` (optional but recommended)

---

## .gitignore File (Recommended)

Create a `.gitignore` file in the root to avoid pushing unnecessary files:

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
backend/.venv/
backend/venv/
*.egg-info/
.pytest_cache/

# Environment
.env
.env.local

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Replit (if you tried Replit)
.replit
replit.nix
```

---

## Troubleshooting

### "fatal: remote origin already exists"

```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/window-measure.git
```

### "Permission denied (publickey)"

Use HTTPS instead of SSH:
```bash
git remote set-url origin https://github.com/YOUR_USERNAME/window-measure.git
```

### "Repository not found"

- Check you created the repo on GitHub first
- Check the URL is correct (YOUR_USERNAME, not literal text)
- Make sure it's public (private repos don't work with Render free tier)

---

## Quick Copy-Paste Commands

**Replace `YOUR_USERNAME` with your actual GitHub username!**

```powershell
# Navigate to Documents
cd C:\Users\Xham\Documents

# Create new folder
mkdir window-measure-deploy
cd window-measure-deploy

# Copy files
Copy-Item -Path "C:\Users\Xham\Documents\AIOS\projects\window-measure\*" -Destination . -Recurse -Exclude @('.git', '__pycache__', '.venv', 'venv')

# Initialize git
git init

# Create .gitignore
@"
__pycache__/
*.py[cod]
.venv/
venv/
.env
.DS_Store
"@ | Out-File -FilePath .gitignore -Encoding utf8

# Add all files
git add .

# Commit
git commit -m "Initial commit - window-measure app"

# Add remote (CHANGE YOUR_USERNAME!)
git remote add origin https://github.com/YOUR_USERNAME/window-measure.git

# Push
git branch -M main
git push -u origin main
```

---

## Next Steps After Push

1. ✅ Verify repo is live on GitHub
2. ✅ Go to Render.com
3. ✅ Connect your GitHub account
4. ✅ Select `window-measure` repository
5. ✅ Configure and deploy!

Your app will be live at: `https://window-measure.onrender.com`

---

## Alternative: Use Render's Git Upload

If you don't want to use GitHub:

1. Go to Render.com
2. New + → Web Service
3. Choose "Public Git repository"
4. Paste: (any public repo URL)

**But this requires GitHub anyway for auto-deploy updates.**

**Recommendation:** Just create the GitHub repo - it's faster and gives you version control!
