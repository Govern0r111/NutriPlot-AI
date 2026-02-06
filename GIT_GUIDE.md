# Git & GitHub Complete Guide for NutriPlot AI

This guide will teach you all the Git commands you need to manage this project as the admin.

---

## 📋 Table of Contents
1. [Initial Setup](#initial-setup)
2. [Daily Workflow Commands](#daily-workflow-commands)
3. [Branch Management](#branch-management)
4. [Review and Merge Pull Requests](#review-and-merge-pull-requests)
5. [Troubleshooting](#troubleshooting)

---

## 🎯 Initial Setup

### Step 1: Create GitHub Repository

**Option A: Via GitHub Website (Recommended for First Time)**
1. Go to https://github.com
2. Click the **"+"** icon (top right) → **"New repository"**
3. Fill in:
   - **Repository name:** `nutriplot-ai`
   - **Description:** "Precision Agriculture Platform with AI-Powered Nutrient Deficiency Detection"
   - **Visibility:** Public (or Private if you prefer)
   - **DON'T** check "Initialize with README" (we already have files)
4. Click **"Create repository"**
5. **Copy the repository URL** (looks like: `https://github.com/YOUR-USERNAME/nutriplot-ai.git`)

---

### Step 2: Initialize Git Locally

Open PowerShell in your project folder and run these commands:

```powershell
# Navigate to your project (if not already there)
cd "C:\Users\abhis\OneDrive\Desktop\NurtiPlot AI"

# Initialize Git repository
git init

# Check Git status (see what files exist)
git status
```

**What this does:**
- `git init` creates a hidden `.git` folder that tracks all changes
- `git status` shows which files are untracked (red) or staged (green)

---

### Step 3: Configure Your Identity

Git needs to know who you are for commit history:

```powershell
# Set your name (use your real name or GitHub username)
git config --global user.name "Your Name"

# Set your email (use your GitHub email)
git config --global user.email "your.email@example.com"

# Verify configuration
git config --list
```

---

### Step 4: Stage Your Files

"Staging" means preparing files to be committed:

```powershell
# Add ALL files to staging area
git add .

# OR add specific files/folders
git add README.md
git add .gitignore

# Check what's staged (should show files in green)
git status
```

**What this does:**
- `git add .` stages ALL files in the current directory
- The `.` means "everything in this folder"
- `.gitignore` tells Git which files to ignore

---

### Step 5: Make Your First Commit

A "commit" is like saving a snapshot of your project:

```powershell
# Create your first commit with a message
git commit -m "Initial commit: Project setup with documentation"

# View commit history
git log --oneline
```

**What this does:**
- Creates a permanent snapshot with a descriptive message
- `-m` flag lets you add the message inline
- Good commit messages are short but descriptive

---

### Step 6: Connect to GitHub

```powershell
# Add GitHub as the remote repository (replace with YOUR URL)
git remote add origin https://github.com/YOUR-USERNAME/nutriplot-ai.git

# Verify remote was added
git remote -v

# Rename branch to 'main' (if it's 'master')
git branch -M main
```

**What this does:**
- `origin` is the nickname for your GitHub repository
- This links your local Git to GitHub

---

### Step 7: Push to GitHub

```powershell
# Push your code to GitHub for the first time
git push -u origin main
```

**What this does:**
- Uploads your local commits to GitHub
- `-u` sets `origin main` as the default, so future pushes just need `git push`
- You may need to authenticate (sign in to GitHub)

**Authentication Options:**
- GitHub will prompt for username/password OR
- Use GitHub Desktop for easier authentication OR
- Set up SSH keys (more advanced)

---

### Step 8: Set Up Branch Protection (Admin Settings)

Now go to GitHub website and protect the `main` branch:

1. Go to your repository on GitHub
2. Click **"Settings"** tab
3. Click **"Branches"** (left sidebar)
4. Click **"Add branch protection rule"**
5. Configure:
   - **Branch name pattern:** `main`
   - ✅ **Require a pull request before merging**
   - ✅ **Require approvals** (set to 1)
   - ✅ **Require status checks to pass** (optional for now)
   - ✅ **Include administrators** (enforce rules on yourself too)
6. Click **"Create"**

**What this does:**
- Nobody (not even you) can push directly to `main`
- All changes must go through Pull Requests
- You must review and approve before merging

---

## 🔄 Daily Workflow Commands

### Your Daily Routine (As Admin)

#### Morning: Get Latest Changes

```powershell
# Switch to main branch
git checkout main

# Pull latest changes from GitHub
git pull origin main
```

---

#### Creating Your Own Feature

```powershell
# Create and switch to new branch
git checkout -b feature/frontend-setup

# Make your changes (edit files, write code)
# ...

# Check what you changed
git status
git diff

# Stage changes
git add .

# Commit with descriptive message
git commit -m "feat: Set up React project with Vite and Tailwind"

# Push branch to GitHub
git push origin feature/frontend-setup
```

**Branch Naming Convention:**
- `feature/` for new features
- `fix/` for bug fixes
- `docs/` for documentation
- Examples: `feature/frontend-map-component`, `fix/auth-token-expiry`

---

#### Creating Pull Request

1. Go to GitHub repository
2. Click **"Pull requests"** tab
3. Click **"New pull request"**
4. Select: `base: main` ← `compare: feature/frontend-setup`
5. Click **"Create pull request"**
6. Add description of what you changed
7. Click **"Create pull request"**

---

## 👥 Reviewing Team Members' Pull Requests

### When Someone Opens a PR:

```powershell
# Fetch all remote branches
git fetch origin

# Check out their branch to test it
git checkout feature/backend-auth-endpoints

# Test their code, review changes
# ...

# If good, go back to GitHub and approve
```

**On GitHub:**
1. Go to **"Pull requests"** tab
2. Click on the PR
3. Click **"Files changed"** to review code
4. Add comments if needed
5. Click **"Review changes"**
   - Select **"Approve"** (if good) OR
   - Select **"Request changes"** (if issues found)
6. If approved, click **"Merge pull request"**
7. Click **"Confirm merge"**
8. Click **"Delete branch"** (cleanup)

---

### After Merging a PR:

```powershell
# Go back to main
git checkout main

# Get the newly merged changes
git pull origin main

# Delete your local copy of merged branch (cleanup)
git branch -d feature/frontend-setup
```

---

## 🌿 Branch Management

### View All Branches

```powershell
# List local branches (* shows current)
git branch

# List remote branches
git branch -r

# List all branches (local + remote)
git branch -a
```

---

### Switch Between Branches

```powershell
# Switch to existing branch
git checkout main
git checkout feature/some-feature

# Create new branch and switch to it
git checkout -b feature/new-feature

# Quick switch to previous branch
git checkout -
```

---

### Delete Branches

```powershell
# Delete local branch (after it's merged)
git branch -d feature/old-feature

# Force delete (if not merged - use carefully!)
git branch -D feature/abandoned-feature

# Delete remote branch
git push origin --delete feature/old-feature
```

---

## 🔍 Useful Inspection Commands

### Check Status

```powershell
# See modified files, staged files, current branch
git status

# Shorter version
git status -s
```

---

### View Changes

```powershell
# See unstaged changes
git diff

# See staged changes
git diff --staged

# See changes in specific file
git diff README.md
```

---

### View History

```powershell
# See commit history (compact)
git log --oneline

# See detailed history
git log

# See last 5 commits
git log -5

# See commits with file changes
git log --stat

# Pretty graph view
git log --oneline --graph --all
```

---

### View Remote Info

```powershell
# See remote repositories
git remote -v

# See remote branches
git branch -r

# See all remote info
git remote show origin
```

---

## 🆘 Troubleshooting

### Problem: Made changes to wrong branch

```powershell
# Save changes temporarily
git stash

# Switch to correct branch
git checkout correct-branch

# Apply saved changes
git stash pop
```

---

### Problem: Need to undo last commit (not pushed yet)

```powershell
# Keep changes but undo commit
git reset --soft HEAD~1

# Remove changes completely (dangerous!)
git reset --hard HEAD~1
```

---

### Problem: Merge conflict

When Git says **"CONFLICT"** during merge:

```powershell
# See which files have conflicts
git status

# Open conflicted files, look for:
<<<<<<< HEAD
Your changes
=======
Their changes
>>>>>>> branch-name

# Edit file to keep what you want
# Remove the <<<, ===, >>> markers

# After fixing all conflicts:
git add .
git commit -m "Resolve merge conflicts"
```

---

### Problem: Accidentally committed sensitive data (.env file)

```powershell
# Remove file from Git but keep locally
git rm --cached .env

# Commit the removal
git commit -m "Remove .env from tracking"

# Push
git push origin main

# Make sure .env is in .gitignore
```

---

### Problem: Need to sync with remote (someone else pushed)

```powershell
# Your push fails because remote has new commits
# Pull first (merge their changes)
git pull origin main

# If conflicts, resolve them
# Then push
git push origin main
```

---

### Problem: Want to discard all local changes

```powershell
# Discard all uncommitted changes (dangerous!)
git checkout .

# OR remove all untracked files too
git clean -fd
```

---

## 📝 Commit Message Best Practices

Good commit messages help everyone understand what changed:

```powershell
# Format: <type>: <description>

# Types:
feat: Add new feature
fix: Fix a bug
docs: Documentation only
style: Formatting, no code change
refactor: Code restructuring
test: Add tests
chore: Maintenance tasks

# Examples:
git commit -m "feat: Add field drawing functionality"
git commit -m "fix: Resolve image upload timeout issue"
git commit -m "docs: Update API documentation"
git commit -m "refactor: Optimize database queries"
```

---

## 🎯 Quick Reference Cheat Sheet

```powershell
# SETUP
git init                          # Initialize repository
git remote add origin <url>       # Connect to GitHub
git push -u origin main           # First push

# DAILY WORKFLOW
git status                        # Check status
git add .                         # Stage all changes
git commit -m "message"           # Commit changes
git push                          # Push to GitHub
git pull                          # Pull from GitHub

# BRANCHING
git checkout -b feature/name      # Create new branch
git checkout main                 # Switch to main
git branch                        # List branches
git branch -d branch-name         # Delete branch

# INSPECTION
git log --oneline                 # View history
git diff                          # See changes
git remote -v                     # See remotes

# EMERGENCY
git stash                         # Save changes temporarily
git stash pop                     # Restore stashed changes
git reset --soft HEAD~1           # Undo last commit
git checkout .                    # Discard all changes
```

---

## 🚀 Next Steps

1. **Run the Initial Setup commands above**
2. **Create your first feature branch**
3. **Make a small change (edit README)**
4. **Create your first Pull Request**
5. **Merge it (approve your own PR to practice)**
6. **Share the repository link with your team**
7. **They can clone it:** `git clone <your-repo-url>`

---

## 💡 Pro Tips

- **Commit often** (small, logical commits are better than huge ones)
- **Pull before you push** (avoid conflicts)
- **Write clear commit messages** (future you will thank you)
- **Never commit secrets** (.env files, API keys)
- **Review your own changes before committing** (`git diff`)
- **Use branches for everything** (never work directly on main)

---

**Need help?** Check out:
- GitHub Docs: https://docs.github.com
- Git Cheat Sheet: https://education.github.com/git-cheat-sheet-education.pdf
- Interactive Tutorial: https://learngitbranching.js.org/

Good luck! 🎉
