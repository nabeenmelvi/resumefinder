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

@echo off
REM Simple, robust deploy script for AI_Resume_ATS → GitHub
REM Usage: run this from the project root in PowerShell (Windows)

echo.
echo ========================================
echo  AI Resume ATS - Simple GitHub Deploy
echo ========================================
echo.

REM Ensure git is available
git --version > nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Git is not installed. Install from: https://git-scm.com/download/win
    pause
    exit /b 1
)

REM Prompt for required info
set /p GIT_FULLNAME="Enter your full name (for git commits): "
set /p GIT_EMAIL="Enter your email (for git commits): "
set /p GITHUB_USERNAME="Enter your GitHub username: "

if "%GIT_FULLNAME%"=="" (
    echo Name cannot be empty. Aborting.
    pause
    exit /b 1
)
if "%GIT_EMAIL%"=="" (
    echo Email cannot be empty. Aborting.
    pause
    exit /b 1
)
if "%GITHUB_USERNAME%"=="" (
    echo GitHub username cannot be empty. Aborting.
    pause
    exit /b 1
)

echo.
echo Configuring git user (global)...
git config --global user.name "%GIT_FULLNAME%"
git config --global user.email "%GIT_EMAIL%"

REM Initialize repo if needed
if not exist ".git" (
    echo Initializing local git repository...
    git init
    git branch -M main
) else (
    echo Local git repository already initialized.
)

REM Set remote origin (overwrite if exists)
echo Setting remote origin to https://github.com/%GITHUB_USERNAME%/AI-Resume-ATS.git
git remote remove origin >nul 2>&1
git remote add origin https://github.com/%GITHUB_USERNAME%/AI-Resume-ATS.git

REM Stage files
echo Staging files...
git add .

REM Commit (create if none or update existing)
echo Creating commit...
git commit -m "Initial commit: AI Resume ATS System" --allow-empty >nul 2>&1

REM Push
echo Pushing to GitHub (you will be prompted for credentials)...
git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo  SUCCESS — pushed to GitHub
    echo ========================================
    echo Repository: https://github.com/%GITHUB_USERNAME%/AI-Resume-ATS
    echo.
    echo Next: open https://vercel.com and import the repository to deploy
else (
    echo.
    echo ========================================
    echo  ERROR: Push failed. See messages above for details.
    echo ========================================
    echo Common fixes:
    echo "- Ensure the GitHub username is correct"
    echo "- Use a Personal Access Token as the password when prompted"
    echo "- If repo exists privately, ensure your token has 'repo' scope"
)

pause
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
