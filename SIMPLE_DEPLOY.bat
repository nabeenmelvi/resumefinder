@echo off
REM Simple AI Resume ATS - GitHub Deployment Script
REM This is the simplest, most reliable version

echo.
echo ========================================
echo  AI Resume ATS - GitHub Deployment
echo ========================================
echo.

REM Check if git is installed
git --version > nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Git is not installed!
    echo Download from: https://git-scm.com/download/win
    pause
    exit /b 1
)

REM Step 1: Get user info
echo STEP 1: Git Configuration
echo.
set /p GIT_NAME="Enter your full name: "
if "%GIT_NAME%"=="" (
    echo ERROR: Name cannot be empty!
    pause
    exit /b 1
)

set /p GIT_EMAIL="Enter your email: "
if "%GIT_EMAIL%"=="" (
    echo ERROR: Email cannot be empty!
    pause
    exit /b 1
)

set /p GITHUB_USERNAME="Enter your GitHub username: "
if "%GITHUB_USERNAME%"=="" (
    echo ERROR: GitHub username cannot be empty!
    pause
    exit /b 1
)

echo.
echo ========================================
echo  Deploying to GitHub
echo ========================================
echo Your Name: %GIT_NAME%
echo Your Email: %GIT_EMAIL%
echo GitHub Username: %GITHUB_USERNAME%
echo Repository: https://github.com/%GITHUB_USERNAME%/AI-Resume-ATS.git
echo.

REM Step 2: Configure git
echo [1] Configuring Git...
git config --global user.name "%GIT_NAME%"
git config --global user.email "%GIT_EMAIL%"

REM Step 3: Initialize repo if needed
if not exist ".git" (
    echo [2] Initializing Git repository...
    git init
    git branch -M main
) else (
    echo [2] Git repository already initialized.
)

REM Step 4: Set remote
echo [3] Setting remote repository...
git remote remove origin >nul 2>&1
git remote add origin https://github.com/%GITHUB_USERNAME%/AI-Resume-ATS.git

REM Step 5: Add files
echo [4] Staging files...
git add .

REM Step 6: Commit
echo [5] Creating commit...
git commit -m "Initial commit: AI Resume ATS System" --allow-empty

REM Step 7: Push
echo [6] Pushing to GitHub...
echo.
echo Please enter your GitHub credentials when prompted:
echo   Username: %GITHUB_USERNAME%
echo   Password: Your Personal Access Token (from https://github.com/settings/tokens)
echo.

git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo  SUCCESS! Repository Created on GitHub
    echo ========================================
    echo.
    echo Your repository: https://github.com/%GITHUB_USERNAME%/AI-Resume-ATS
    echo.
    echo Next Steps - Deploy to Vercel:
    echo ========================================
    echo 1. Go to https://vercel.com
    echo 2. Click "Sign Up" then "Continue with GitHub"
    echo 3. Authorize Vercel to access your GitHub
    echo 4. Click "Add New" - "Project"
    echo 5. Click "Import Git Repository"
    echo 6. Find "AI-Resume-ATS" and click Import
    echo 7. Click "Deploy"
    echo 8. Wait 2-5 minutes
    echo 9. Get your live URL!
    echo.
    echo Your live app will be at: https://ai-resume-ats.vercel.app
    echo.
) else (
    echo.
    echo ========================================
    echo  ERROR: Push Failed!
    echo ========================================
    echo.
    echo Common solutions:
    echo 1. Make sure your GitHub username is correct
    echo 2. Generate a Personal Access Token:
    echo    - Go to: https://github.com/settings/tokens
    echo    - Click "Generate new token (classic)"
    echo    - Select "repo" scope
    echo    - Use the token as your password
    echo 3. Make sure your internet connection is working
    echo.
)

echo Press any key to exit...
pause > nul
