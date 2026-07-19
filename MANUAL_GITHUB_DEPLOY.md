# Manual GitHub Deployment (Step-by-Step)

If the deploy.bat script has issues, follow these manual commands in PowerShell:

## ✅ Step 1: Configure Git User (First Time Only)

```powershell
git config --global user.name "Your Full Name"
git config --global user.email "your.email@example.com"
```

**Example:**
```powershell
git config --global user.name "John Doe"
git config --global user.email "john@gmail.com"
```

## ✅ Step 2: Initialize Git in Your Project

```powershell
cd "c:\Users\DELL\Downloads\AI_Resume_ATS brother\AI_Resume_ATS"

git init
git branch -M main
```

## ✅ Step 3: Add Remote GitHub Repository

**Replace `YOUR_USERNAME` with your actual GitHub username:**

```powershell
git remote add origin https://github.com/YOUR_USERNAME/AI-Resume-ATS.git
```

**Example:**
```powershell
git remote add origin https://github.com/johndoe123/AI-Resume-ATS.git
```

Verify it worked:
```powershell
git remote -v
```

## ✅ Step 4: Stage All Files

```powershell
git add .
```

## ✅ Step 5: Create First Commit

```powershell
git commit -m "Initial commit: AI Resume ATS System"
```

## ✅ Step 6: Push to GitHub

```powershell
git push -u origin main
```

**What happens next:**
- PowerShell will prompt you for credentials
- **Username:** Your GitHub username
- **Password:** Your GitHub Personal Access Token (NOT your password!)

### 🔑 Getting Your GitHub Personal Access Token

1. Go to: https://github.com/settings/tokens
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. **Token name:** `AI-Resume-ATS-Deploy`
4. **Expiration:** 90 days (or No expiration)
5. **Scopes:** Check ✅ `repo` (all sub-items auto-check)
6. Click **"Generate token"**
7. **COPY THE TOKEN** (you only see it once!)
8. Paste it as the password in PowerShell

---

## 🔍 Verify Success

After `git push` completes, verify:

```powershell
# Check remote
git remote -v

# Check current branch
git branch

# View commit history
git log --oneline
```

Should show:
```
origin  https://github.com/YOUR_USERNAME/AI-Resume-ATS.git (fetch)
origin  https://github.com/YOUR_USERNAME/AI-Resume-ATS.git (push)

* main
  Initial commit: AI Resume ATS System
```

---

## ❌ If You Get Errors

### Error: "fatal: empty ident name"
**Fix:** Configure git user first
```powershell
git config --global user.name "Your Name"
git config --global user.email "your.email@gmail.com"
```

### Error: "repository not found" or "403 Forbidden"
**Fix:** Check your GitHub username and token are correct
```powershell
# Remove wrong remote
git remote remove origin

# Add correct one
git remote add origin https://github.com/YOUR_CORRECT_USERNAME/AI-Resume-ATS.git
```

### Error: "src refspec main does not match"
**Fix:** Create a commit first
```powershell
git add .
git commit -m "Initial commit"
git push -u origin main
```

### Error: "branch 'main' set up to track 'origin/main'"
**This is OK!** It means it's tracking correctly. Just means the remote branch already exists.

---

## ✅ Complete Example Workflow

```powershell
# Configure git (first time only)
git config --global user.name "John Doe"
git config --global user.email "john@gmail.com"

# Navigate to project
cd "c:\Users\DELL\Downloads\AI_Resume_ATS brother\AI_Resume_ATS"

# Initialize
git init
git branch -M main

# Add remote (replace johndoe123 with YOUR username)
git remote add origin https://github.com/johndoe123/AI-Resume-ATS.git

# Stage, commit, push
git add .
git commit -m "Initial commit: AI Resume ATS System"
git push -u origin main

# PowerShell will ask for:
# Username: johndoe123
# Password: ghp_xxxxxxxxxxxxxxxxxxxx (your Personal Access Token)
```

---

## 🎉 Success!

If you see:
```
Enumerating objects: 123, done.
Counting objects: 100% (123/123), done.
Delta compression using up to 8 threads
...
To https://github.com/yourusername/AI-Resume-ATS.git
 * [new branch]      main -> main
Branch 'main' set up to track remote branch 'main' from 'origin'.
```

✅ **You're done with GitHub!**

Next: Deploy to Vercel → https://QUICK_DEPLOY.md
