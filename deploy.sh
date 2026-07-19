#!/bin/bash
# Deploy script for AI Resume ATS to GitHub (macOS/Linux)

echo "========================================"
echo " AI Resume ATS - GitHub Deployment"
echo "========================================"
echo ""

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "ERROR: Git is not installed!"
    echo "Install using: brew install git (macOS) or apt install git (Linux)"
    exit 1
fi

# Initialize git if needed
if [ ! -d ".git" ]; then
    echo "Initializing Git repository..."
    git init
    echo ""
fi

# Get git user info
GIT_USER=$(git config --get user.name)
if [ -z "$GIT_USER" ]; then
    echo "Git user not configured. Setting up..."
    read -p "Enter your GitHub username: " GIT_USER
    read -p "Enter your email: " GIT_EMAIL
    git config --global user.name "$GIT_USER"
    git config --global user.email "$GIT_EMAIL"
    echo "Git configured!"
    echo ""
fi

echo "Available Git operations:"
echo "1 = Add and commit all changes"
echo "2 = Push to GitHub"
echo "3 = Add remote origin"
echo "4 = Do everything (add, commit, push)"
echo ""
read -p "Select option (1-4): " CHOICE

case $CHOICE in
    1)
        read -p "Enter commit message: " COMMIT_MSG
        git add .
        git commit -m "$COMMIT_MSG"
        echo "Committed!"
        echo ""
        ;;
    2)
        git push -u origin main
        echo "Pushed to GitHub!"
        echo ""
        ;;
    3)
        read -p "Enter your GitHub username: " GITHUB_USERNAME
        git remote add origin https://github.com/$GITHUB_USERNAME/AI-Resume-ATS.git
        git branch -M main
        echo "Remote origin added!"
        echo ""
        ;;
    4)
        read -p "Enter your GitHub username: " GITHUB_USERNAME
        read -p "Enter commit message: " COMMIT_MSG
        
        echo ""
        echo "Step 1: Adding remote origin..."
        git remote remove origin 2>/dev/null || true
        git remote add origin https://github.com/$GITHUB_USERNAME/AI-Resume-ATS.git
        git branch -M main
        
        echo "Step 2: Adding files..."
        git add .
        
        echo "Step 3: Committing..."
        git commit -m "$COMMIT_MSG"
        
        echo "Step 4: Pushing to GitHub..."
        git push -u origin main
        
        echo ""
        echo "========================================"
        echo " Deployment Complete!"
        echo "========================================"
        echo "Repository: https://github.com/$GITHUB_USERNAME/AI-Resume-ATS"
        echo ""
        echo "Next steps:"
        echo "1. Go to Vercel: https://vercel.com"
        echo "2. Click 'Add New Project'"
        echo "3. Import your GitHub repository"
        echo "4. Deploy!"
        echo ""
        ;;
    *)
        echo "Invalid option!"
        ;;
esac
