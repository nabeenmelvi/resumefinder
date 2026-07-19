# Deployment Guide: GitHub & Vercel

## Part 1: Deploy to GitHub

### Step 1: Create a GitHub Account & Repository
1. Go to [github.com](https://github.com) and sign up (if needed)
2. Click **+ New** → **New repository**
3. Repository name: `AI-Resume-ATS`
4. Description: `AI-powered Resume Screening & Applicant Tracking System`
5. Select **Public** (or Private if preferred)
6. **Do NOT** initialize with README (we already have one)
7. Click **Create repository**

### Step 2: Push Project to GitHub (from PowerShell)

```powershell
# Navigate to project directory
cd "c:\Users\DELL\Downloads\AI_Resume_ATS brother\AI_Resume_ATS"

# Initialize git (if not already done)
git init

# Add all files (except those in .gitignore)
git add .

# Commit changes
git commit -m "Initial commit: AI Resume ATS System"

# Add remote origin (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/AI-Resume-ATS.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

**Note:** You'll be prompted for GitHub credentials. Use:
- Username: Your GitHub username
- Password: Your GitHub Personal Access Token (not your password!)

### Step 3: Generate GitHub Personal Access Token
1. Go to [github.com/settings/tokens](https://github.com/settings/tokens)
2. Click **Generate new token** → **Generate new token (classic)**
3. **Token name:** `AI-Resume-ATS-Deploy`
4. **Expiration:** 90 days (or No expiration)
5. **Scopes:** Check `repo` (all sub-items will auto-check)
6. Click **Generate token**
7. **Copy the token** (you'll only see it once!)
8. Use this token as your password in the git push command above

---

## Part 2: Deploy to Vercel

### Important Notes about Vercel + Streamlit:
- ✅ Vercel supports Streamlit deployments
- ⚠️ Database: SQLite on Vercel is ephemeral (data lost on redeploys)
- ⚠️ File uploads: Use Vercel Blob or external storage for persistence
- ✅ For demo/testing: Works great out-of-the-box
- ⚠️ Production: Consider migrating to PostgreSQL + external storage

### Step 1: Create Vercel Account & Link GitHub
1. Go to [vercel.com](https://vercel.com)
2. Click **Sign Up** → **Continue with GitHub**
3. Authorize Vercel to access your GitHub account
4. You're now signed in!

### Step 2: Deploy the Project
1. On Vercel dashboard, click **Add New...** → **Project**
2. Select **Import Git Repository**
3. Search for `AI-Resume-ATS` and click **Import**
4. **Project name:** `ai-resume-ats` (or custom name)
5. **Framework Preset:** Select **Other** (Streamlit is auto-detected)
6. Click **Deploy**

Vercel will now:
- Build your project (~2-5 minutes)
- Install dependencies from `requirements.txt`
- Download spaCy model
- Launch your Streamlit app

### Step 3: Access Your Deployed App
- After deployment completes, Vercel gives you a live URL
- Example: `https://ai-resume-ats.vercel.app`
- Share this URL with recruiters!

---

## Part 3: Enable Auto-Deployment (Optional)

### Auto-Deploy on GitHub Push
1. On Vercel, open your project
2. Go to **Settings** → **Git**
3. Under "Deploy on push", confirm it's **Enabled**
4. Now every time you push to GitHub, Vercel auto-deploys!

```powershell
# Make a change, commit, and push:
git add .
git commit -m "Update dashboard styling"
git push origin main
# → Vercel automatically deploys your update!
```

---

## Part 4: Important Configuration for Vercel

### Environment Variables
If you need environment variables (API keys, etc.):

1. On Vercel dashboard → **Settings** → **Environment Variables**
2. Add variables:
   - `STREAMLIT_SERVER_HEADLESS=true`
   - `DATABASE_URL=` (if using external database)
3. **Save** and redeploy

### Current Configuration (vercel.json)
Already configured to:
- ✅ Install requirements
- ✅ Download spaCy model
- ✅ Set Streamlit headless mode
- ✅ Enable CORS for web access

---

## Part 5: Potential Issues & Solutions

### Issue 1: "Module not found" Error
**Solution:**
```bash
# Ensure all dependencies are in requirements.txt
pip freeze > requirements.txt
git add requirements.txt
git commit -m "Update dependencies"
git push origin main
```

### Issue 2: SQLite Database Data Lost After Deploy
**Why:** Vercel is stateless; data doesn't persist between deploys
**Solution Options:**
- Use demo data (users test, then reset)
- Migrate to PostgreSQL (GitHub or Railway)
- Use Supabase (free PostgreSQL)

### Issue 3: "spaCy Model Download Failed"
**Solution:** Vercel build logs show this. Can pre-download or skip:
```bash
# In config.py, make spaCy optional
# Already done in your parser/resume_parser.py ✅
```

### Issue 4: App is Slow
**Solution:**
- Vercel cold starts can be slow (~10-30s first request)
- Re-run to warm up
- Consider upgrading Vercel plan for faster servers

---

## Part 6: Testing Locally Before Deploy

```powershell
# Ensure .venv is activated
cd "c:\Users\DELL\Downloads\AI_Resume_ATS brother\AI_Resume_ATS"

# Test the app locally
streamlit run app.py

# Opens at http://localhost:8501
# Test all features before pushing!
```

---

## Part 7: Folder Structure on GitHub

Your GitHub repo will have:
```
AI-Resume-ATS/
├── .gitignore              ← Excludes venv, __pycache__, etc.
├── .streamlit/
│   └── config.toml         ← Streamlit configuration
├── vercel.json             ← Vercel deployment config
├── app.py
├── config.py
├── database.py
├── requirements.txt
├── README.md
├── parser/
├── ats/
├── ml/
├── dashboard/
├── utils/
├── tests/
├── datasets/
├── documentation/
└── ... (other files)
```

---

## Part 8: Quick Command Reference

### Git Commands
```powershell
# Check status
git status

# Add changes
git add .

# Commit
git commit -m "Your message here"

# Push to GitHub
git push origin main

# Pull latest from GitHub
git pull origin main

# View commit history
git log
```

### Common Deployment Workflow
```powershell
# 1. Make changes to code
# 2. Test locally
streamlit run app.py

# 3. Commit and push
git add .
git commit -m "Describe your changes"
git push origin main

# 4. Vercel auto-deploys (watch on vercel.com dashboard)
```

---

## Summary

| Platform | Status | Link |
|----------|--------|------|
| **GitHub** | ✅ Repository | https://github.com/YOUR_USERNAME/AI-Resume-ATS |
| **Vercel** | ✅ Live App | https://ai-resume-ats.vercel.app |
| **Local** | ✅ Testing | http://localhost:8501 |

---

## Need Help?

- **GitHub Issues:** Report bugs via GitHub Issues tab
- **Vercel Logs:** Check `Deployments` → `Logs` in Vercel dashboard
- **Streamlit Docs:** [docs.streamlit.io](https://docs.streamlit.io)
- **Vercel Docs:** [vercel.com/docs](https://vercel.com/docs)
