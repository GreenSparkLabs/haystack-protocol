# GitHub Repository Setup Guide

This guide will help you create and push your repository to GitHub.

## Prerequisites

1. You need a GitHub account. If you don't have one, create it at https://github.com
2. Install GitHub CLI (gh) if you haven't already:
   ```bash
   # On Ubuntu/Debian
   sudo apt install gh
   
   # Or download from https://cli.github.com
   ```

## Option 1: Using GitHub CLI (Recommended)

1. Authenticate with GitHub:
   ```bash
   gh auth login
   ```

2. Create the repository on GitHub:
   ```bash
   gh repo create haystack-protocol --public --source=. --remote=origin --push
   ```
   
   Or if you prefer a private repository:
   ```bash
   gh repo create haystack-protocol --private --source=. --remote=origin --push
   ```

## Option 2: Manual Setup via Web Interface

1. Go to https://github.com/new
2. Repository name: `haystack-protocol`
3. Description: "Advanced Traffic Anonymization Setup - Complete Network Anonymity and IP Masking Solution"
4. Choose Public or Private
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

7. After creating, run these commands:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/haystack-protocol.git
   git branch -M main
   git push -u origin main
   ```
   
   Replace `YOUR_USERNAME` with your GitHub username.

## Option 3: Using SSH (if you have SSH keys set up)

If you prefer SSH URLs:
```bash
git remote add origin git@github.com:YOUR_USERNAME/haystack-protocol.git
git branch -M main
git push -u origin main
```

## Verify Setup

After pushing, verify your repository:
```bash
git remote -v
gh repo view
```

## Next Steps

- Set up branch protection rules
- Configure repository settings
- Add collaborators if needed
- Create issues for tracking tasks
- Set up project boards

