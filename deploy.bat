@echo off
REM Deploy script for AI Resume ATS to GitHub
REM This script automates the GitHub push process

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

REM First, configure git user globally
echo Configuring Git user...
set /p GIT_NAME="Enter your full name (for git commits): "
set /p GIT_EMAIL="Enter your email: "

git config --global user.name "%GIT_NAME%"
git config --global user.email "%GIT_EMAIL%"
echo Git user configured: %GIT_NAME% ^(%GIT_EMAIL%^)
echo.

REM Check if git has been initialized
if not exist ".git" (
    echo Initializing Git repository...
    git init
    git branch -M main
    echo.
)

echo.
echo Available Git operations:
echo 1 = Add and commit all changes
echo 2 = Push to GitHub
echo 3 = Add remote origin (setup only)
echo 4 = Full Setup (init remote, add, commit, push everything)
echo.
set /p CHOICE="Select option (1-4): "

if "%CHOICE%"=="1" (
    echo.
    set /p COMMIT_MSG="Enter commit message: "
    git add .
    git commit -m "%COMMIT_MSG%"
    echo Committed!
    echo.
) else if "%CHOICE%"=="2" (
    echo.
    git push -u origin main
    echo Pushed to GitHub!
    echo.
) else if "%CHOICE%"=="3" (
    echo.
    set /p GITHUB_USERNAME="Enter your GitHub username: "
    if "%GITHUB_USERNAME%"=="" (
        echo ERROR: GitHub username cannot be empty!
        pause
        exit /b 1
    )
    git remote remove origin >nul 2>&1
    git remote add origin https://github.com/%GITHUB_USERNAME%/AI-Resume-ATS.git
    echo Remote origin added: https://github.com/%GITHUB_USERNAME%/AI-Resume-ATS.git
    echo.
) else if "%CHOICE%"=="4" (
    echo.
    set /p GITHUB_USERNAME="Enter your GitHub username: "
    if "%GITHUB_USERNAME%"=="" (
        echo ERROR: GitHub username cannot be empty!
        pause
        exit /b 1
    )
    
    set /p COMMIT_MSG="Enter commit message (default: 'Initial commit'): "
    if "%COMMIT_MSG%"=="" set COMMIT_MSG=Initial commit: AI Resume ATS System
    
    echo.
    echo ========================================
    echo  Starting Full Deployment
    echo ========================================
    echo.
    
    echo Step 1: Configuring remote origin...
    git remote remove origin >nul 2>&1
    git remote add origin https://github.com/%GITHUB_USERNAME%/AI-Resume-ATS.git
    echo Repository: https://github.com/%GITHUB_USERNAME%/AI-Resume-ATS.git
    echo.
    
    echo Step 2: Staging files...
    git add .
    echo Files staged.
    echo.
    
    echo Step 3: Creating commit...
    git commit -m "%COMMIT_MSG%" --allow-empty
    echo Commit created.
    echo.
    
    echo Step 4: Pushing to GitHub...
    echo Please note: This will prompt for your GitHub credentials
    echo.
    git push -u origin main
    
    if %errorlevel% equ 0 (
        echo.
        echo ========================================
        echo  SUCCESS! Deployment Complete!
        echo ========================================
        echo Repository: https://github.com/%GITHUB_USERNAME%/AI-Resume-ATS
        echo.
        echo Next steps:
        echo 1. Go to Vercel: https://vercel.com
        echo 2. Sign in with GitHub
        echo 3. Click "Add New" - "Project"
        echo 4. Click "Import Git Repository"
        echo 5. Find and select "AI-Resume-ATS"
        echo 6. Click "Deploy"
        echo.
    ) else (
        echo.
        echo ========================================
        echo  ERROR: Push failed!
        echo ========================================
        echo Check the error above. Common causes:
        echo - GitHub username is incorrect
        echo - You don't have a GitHub account
        echo - GitHub credentials are wrong
        echo.
    )
) else (
    echo Invalid option!
)

pause
