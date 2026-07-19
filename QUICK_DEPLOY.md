# 🚀 Quick Deployment Guide: GitHub + Vercel

## ⚡ QUICK START (5 minutes)

### Step 1: Push to GitHub (PowerShell)
```powershell
cd "c:\Users\DELL\Downloads\AI_Resume_ATS brother\AI_Resume_ATS"

# Run the deployment script
.\deploy.bat

# Follow the prompts:
# - Choose option 4 (do everything)
# - Enter your GitHub username
# - Enter commit message: "Initial commit: AI Resume ATS"
```

### Step 2: Deploy to Vercel (Web)
1. Go to **[vercel.com](https://vercel.com)**
2. Sign in with GitHub (authorize if needed)
3. Click **"Add New..."** → **"Project"**
4. Click **"Import Git Repository"**
5. Search for **"AI-Resume-ATS"** and click it
6. Click **"Deploy"**
7. Wait 2-5 minutes ⏳
8. Get your live URL! 🎉

---

## 📋 MANUAL STEPS (If deploy.bat doesn't work)

### GitHub Setup
```powershell
# Initialize git
git init

# Configure git (first time only)
git config --global user.name "Your Name"
git config --global user.email "your.email@gmail.com"

# Add GitHub remote
git remote add origin https://github.com/YOUR_USERNAME/AI-Resume-ATS.git

# Rename to main branch
git branch -M main

# Add, commit, push
git add .
git commit -m "Initial commit: AI Resume ATS"
git push -u origin main
```

---

## ✅ What Gets Deployed

✅ **Included:**
- app.py (Streamlit frontend)
- All Python modules (parser, ats, ml, dashboard, utils)
- requirements.txt (dependencies)
- Database schema (auto-created)
- Tests

❌ **Excluded** (in .gitignore):
- .venv/ (virtual environment)
- database.db (SQLite file - ephemeral on Vercel)
- uploads/ (user files - ephemeral)
- reports/ (generated files)
- __pycache__/ (Python cache)

---

## 🔗 Your URLs After Deployment

| Platform | URL |
|----------|-----|
| **GitHub Repo** | `https://github.com/YOUR_USERNAME/AI-Resume-ATS` |
| **GitHub Clone** | `git clone https://github.com/YOUR_USERNAME/AI-Resume-ATS.git` |
| **Vercel Live App** | `https://ai-resume-ats.vercel.app` (or custom domain) |

---

## 🔧 Configuration Files Created

- **`.gitignore`** ← Excludes unnecessary files
- **`.streamlit/config.toml`** ← Streamlit settings
- **`vercel.json`** ← Vercel deployment config
- **`DEPLOYMENT_GUIDE.md`** ← Full deployment docs (this guide)
- **`deploy.bat`** ← Automated Windows deployment script
- **`deploy.sh`** ← Automated macOS/Linux deployment script

---

## ⚠️ Important Notes

### ⚠️ Database Persistence
- SQLite on Vercel is **ephemeral** (data resets on redeploy)
- ✅ Fine for: Demo, testing, learning
- ⚠️ For production: Use PostgreSQL (Supabase, Railway, etc.)

### ⚠️ File Uploads
- Uploaded resumes stored locally → lost on redeploy
- ✅ For testing: Use demo data
- ⚠️ For production: Use Vercel Blob or AWS S3

### ✅ spaCy Model Download
- Vercel will auto-download en_core_web_sm (~90MB)
- Falls back to regex if download fails
- No manual setup needed

---

## 📊 Verification Checklist

- [ ] GitHub repository created
- [ ] git initialized and configured locally
- [ ] All files committed and pushed to main branch
- [ ] Vercel account created
- [ ] Repository imported to Vercel
- [ ] Deployment completed (check build logs)
- [ ] App is live at Vercel URL
- [ ] Can login with `admin` / `Admin@123`
- [ ] Upload & parse a test resume
- [ ] Create a test job description
- [ ] Run ATS matching
- [ ] View dashboard

---

## 🆘 Troubleshooting

### "git is not a recognized command"
→ Install Git: [git-scm.com](https://git-scm.com/download/win)

### "GitHub says 'repository not found'"
→ Check that GitHub repository is created and username is correct

### "Vercel build failed"
→ Check Vercel dashboard → Deployments → Logs for error details

### "Module not found" error on Vercel
→ Update requirements.txt:
```bash
pip freeze > requirements.txt
git add requirements.txt
git commit -m "Update dependencies"
git push origin main
```

### "Vercel asks for payment"
→ Use free tier ($0/month for Streamlit apps)

---

## 🎓 Learning Resources

- **Git Basics:** [git-scm.com/book](https://git-scm.com/book/en/v2)
- **GitHub Guides:** [guides.github.com](https://guides.github.com)
- **Streamlit Deployment:** [docs.streamlit.io/deploy](https://docs.streamlit.io/deploy)
- **Vercel Docs:** [vercel.com/docs](https://vercel.com/docs)

---

## 🎉 You're Done!

Your AI Resume ATS System is now:
- ✅ Backed up on GitHub
- ✅ Live on Vercel
- ✅ Auto-deploys on every push
- ✅ Accessible to anyone via URL

**Share your Vercel URL with recruiters!** 🚀
