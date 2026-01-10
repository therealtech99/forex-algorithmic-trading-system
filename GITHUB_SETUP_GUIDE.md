# GitHub Setup Guide

This guide will help you push your project to GitHub and make your contributions visible on your GitHub profile.

## Step 0: Configure Git with Your New GitHub Account

Before pushing to GitHub, make sure your Git is configured with your new account details:

```bash
# Set your name (can be your GitHub username or real name)
git config user.name "YOUR_NAME"

# Set your email (should match your GitHub account email)
git config user.email "your_new_email@example.com"

# Verify your configuration
git config --list | findstr user
```

**Important**: Use the email associated with your new GitHub account. If you want to keep this configuration only for this repository (not global), add `--local` flag:

```bash
git config --local user.name "YOUR_NAME"
git config --local user.email "your_new_email@example.com"
```

**Update the existing commit author** (optional, if you want the initial commit to show your new account):
```bash
git commit --amend --author="YOUR_NAME <your_new_email@example.com>" --no-edit
```

Or if you prefer, you can just proceed - future commits will use your new account info!

## Step 1: Create a GitHub Repository

1. **Go to GitHub.com** and sign in to your new GitHub account

2. **Click the "+" icon** in the top right corner and select "New repository"

3. **Repository Settings:**
   - **Repository name**: `forex-algorithmic-trading-system` (or any name you prefer)
   - **Description**: "Advanced Forex Algorithmic Trading System with GUI, backtesting, and risk management"
   - **Visibility**: Choose Public (to show on your profile) or Private (for private work)
   - **⚠️ IMPORTANT**: DO NOT initialize with README, .gitignore, or license (we already have these)

4. **Click "Create repository"**

## Step 2: Connect Local Repository to GitHub

After creating the repository, GitHub will show you commands. Use these commands in your terminal:

```bash
# Add the remote repository (replace YOUR_USERNAME with your GitHub username)
# Example: git remote add origin https://github.com/therealtech99/forex-algorithmic-trading-system.git
git remote add origin https://github.com/YOUR_USERNAME/forex-algorithmic-trading-system.git

# Rename branch to 'main' (GitHub uses 'main' by default)
git branch -M main

# Push your code to GitHub
git push -u origin main
```

**If you're asked for credentials:**
- **Username**: Your GitHub username
- **Password**: Use a Personal Access Token (NOT your GitHub password)
  - Go to GitHub.com → Settings → Developer settings → Personal access tokens → Tokens (classic)
  - Generate new token (classic)
  - Give it a name like "Local Git"
  - Select scopes: `repo` (full control of private repositories)
  - Generate token and copy it (you'll only see it once)
  - Use this token as your password

## Step 3: Verify Your Push

1. Go back to your GitHub repository page
2. You should see all your files uploaded
3. Your contribution graph will show activity for today!

## Step 4: Make Your Profile Stand Out (Optional but Recommended)

### Create a GitHub Profile README

This creates a special README that displays on your GitHub profile page.

1. **Create a new repository** with the exact name: `therealtech99` (must match your GitHub username exactly)
   - Must be public
   - Must have the same name as your username

2. **In that repository**, create a file named `README.md` in the root

3. **Add profile content** - Here's a template customized for your account:

```markdown
# Hi, I'm therealtech99 👋

## 🚀 About Me
- 🔭 I'm currently working on: Advanced Forex Algorithmic Trading Systems
- 🌱 I'm learning: Algorithmic trading, quantitative finance, and risk management
- 💼 Building professional trading solutions with Python
- 📧 Email: therealteach99@gmail.com

## 💻 Technologies & Tools

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)

## 📊 GitHub Stats

![GitHub Stats](https://github-readme-stats.vercel.app/api?username=therealtech99&show_icons=true&theme=radical)

## 🔥 Featured Projects

### [Forex Algorithmic Trading System](https://github.com/therealtech99/forex-algorithmic-trading-system)
Advanced trading system with:
- Multi-timeframe analysis
- Walk-forward optimization
- Portfolio risk management
- Professional GUI interface

## 📈 Contribution Graph

![GitHub Contribution Graph](https://github-readme-activity-graph.vercel.app/graph?username=therealtech99&theme=github)

## 🌐 Connect with Me

- [GitHub](https://github.com/therealtech99)
- [Email](mailto:therealteach99@gmail.com)

---

⭐️ From [therealtech99](https://github.com/therealtech99)
```

4. **Commit and push** this README.md file
   - It will automatically appear on your profile at `github.com/therealtech99`

## Step 5: Keep Your Contributions Green

To maintain an active GitHub profile:

### Daily Commits
Make regular commits to show consistent activity:
```bash
git add .
git commit -m "Your commit message"
git push
```

### Best Practices:
- **Commit often**: Small, logical commits are better than large ones
- **Write meaningful commit messages**: Describe what you changed and why
- **Make contributions visible**: Push your commits to GitHub regularly

### Commit Message Format:
```
Type: Brief description

More detailed explanation if needed
- What changed
- Why it changed
- Any breaking changes
```

Examples:
- `feat: Add new RSI strategy with customizable periods`
- `fix: Resolve position sizing calculation bug`
- `docs: Update README with installation instructions`
- `refactor: Optimize backtesting performance`

## Step 6: Add Repository Topics (Optional)

On your repository page:
1. Click the gear icon next to "About"
2. Add topics like: `python`, `trading`, `forex`, `algorithmic-trading`, `backtesting`, `finance`, `mt5`, `risk-management`

This helps others discover your project!

## Troubleshooting

### Issue: "remote: Support for password authentication was removed"
**Solution**: Use a Personal Access Token instead of your password (see Step 2)

### Issue: "Permission denied (publickey)"
**Solution**: 
- Option 1: Use HTTPS URL instead of SSH
- Option 2: Set up SSH keys: https://docs.github.com/en/authentication/connecting-to-github-with-ssh

### Issue: Branch names don't match
**Solution**: 
```bash
git branch -M main  # Rename to 'main'
git push -u origin main
```

## Quick Reference Commands

```bash
# Check repository status
git status

# See your commit history
git log --oneline

# Check remote repository
git remote -v

# Update local repository from GitHub
git pull

# Push changes to GitHub
git push

# Create a new branch
git checkout -b feature-name

# Switch branches
git checkout branch-name
```

---

**Note**: Remember to never commit sensitive files like:
- `.env` files
- `saved_credentials.json`
- API keys or passwords
- Personal data

These are already in your `.gitignore` file!

