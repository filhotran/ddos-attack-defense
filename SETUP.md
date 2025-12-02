# Setup & GitHub Instructions

## Quick Start

### 1. Download Files
All files are ready in the output folder:
- `syn_flood.py`
- `firewall_rules.py`
- `run_simulation.py`
- `README.md`
- `LICENSE`
- `.gitignore`

### 2. Create a Local Folder
```bash
mkdir ~/ddos_project
cd ~/ddos_project
```

### 3. Copy Downloaded Files
Copy all the files you downloaded into this folder.

### 4. Verify Installation
```bash
# Check you have all required files
ls -la
# Should show:
# - syn_flood.py
# - firewall_rules.py
# - run_simulation.py
# - README.md
# - LICENSE
# - .gitignore
```

---

## Creating a GitHub Repository

### Step 1: Create Repository on GitHub

1. Go to https://github.com/new
2. **Repository name**: `ddos-attack-defense`
3. **Description**: `SYN Flood Attack & Defense Simulation with Mininet`
4. **Visibility**: Public (so professors can see it)
5. **Initialize with**: Leave unchecked (we'll push existing files)
6. Click **Create repository**

### Step 2: Push Files to GitHub

In your terminal, in the `/ddos_project` folder:

```bash
# Initialize git
git init

# Add GitHub as remote
# REPLACE "YOUR_USERNAME" with your actual GitHub username
git remote add origin https://github.com/YOUR_USERNAME/ddos-attack-defense.git

# Add all files
git add .

# Commit
git commit -m "Initial commit: SYN flood attack & defense simulation"

# Push to GitHub
# You may be asked for GitHub username/password or personal access token
git branch -M main
git push -u origin main
```

### Step 3: Verify on GitHub

1. Go to https://github.com/YOUR_USERNAME/ddos-attack-defense
2. Should see all your files there
3. README.md should display nicely

---

## Alternative: Using GitHub CLI (Easiest)

If you have GitHub CLI installed:

```bash
cd ~/ddos_project
gh repo create ddos-attack-defense --public --source=. --remote=origin --push
```

---

## Testing Locally (Before Running on Mininet)

### Check Python Syntax
```bash
python3 -m py_compile syn_flood.py
python3 -m py_compile firewall_rules.py
python3 -m py_compile run_simulation.py

# If no errors, syntax is correct
```

### Check Requirements
```bash
# Check if Scapy is installed
python3 -c "from scapy.all import IP, TCP; print('✓ Scapy installed')"

# Check if Mininet is installed
sudo mn --version

# Check if you can run with sudo
sudo echo "✓ Sudo works"
```

---

## Running the Simulation

### Full Demonstration
```bash
sudo python3 run_simulation.py --mode full
```

### Interactive CLI
```bash
sudo python3 run_simulation.py --mode cli
```

---

## Project Summary

**What you have:**
- 458 lines of clean, focused Python code
- 3 main components: attack tool, defense rules, orchestrator
- Comprehensive README with examples
- Full LICENSE for educational use
- .gitignore for Python projects

**What it does:**
- Demonstrates SYN flood DDoS attack
- Shows 3 defense mechanisms working together
- Uses Mininet for safe, isolated testing
- Provides clear metrics to prove defenses work

**Perfect for:**
- Computer Networks course projects
- Security education
- Portfolio demonstration
- Understanding real-world DDoS defenses

---

## Troubleshooting

### "Permission denied" when running
```bash
# Make scripts executable
chmod +x syn_flood.py firewall_rules.py run_simulation.py

# Then run with sudo
sudo python3 run_simulation.py --mode full
```

### "ModuleNotFoundError: No module named 'mininet'"
```bash
# Install Mininet
sudo apt-get update
sudo apt-get install mininet
```

### "ModuleNotFoundError: No module named 'scapy'"
```bash
# Install Scapy
pip install scapy
```

### Mininet fails to start
```bash
# Mininet needs network namespaces
# Only works on Linux (not macOS, not Windows)
# Run on Ubuntu/Debian VM if needed
```

---

## GitHub Tips

### Add More Files Later
```bash
# Add a file
cp new_file.py ~/ddos_project/
cd ~/ddos_project
git add new_file.py
git commit -m "Add new_file.py"
git push
```

### Fix a Mistake
```bash
# Edit file
nano syn_flood.py

# Commit changes
git add syn_flood.py
git commit -m "Fix bug in syn_flood.py"
git push
```

### Add a .md File for Notes
Create `NOTES.md` in the folder and commit it:
```bash
echo "# My Project Notes" > NOTES.md
git add NOTES.md
git commit -m "Add project notes"
git push
```

---

## Sharing Your Repository

Once on GitHub, you can share with professors/team:

```
https://github.com/YOUR_USERNAME/ddos-attack-defense
```

They can:
- View your code
- Clone it: `git clone https://github.com/YOUR_USERNAME/ddos-attack-defense.git`
- Download ZIP: GitHub → Code → Download ZIP

---

## What's Next?

1. ✅ Download files
2. ✅ Create GitHub account (if you don't have one)
3. ✅ Create repository on GitHub
4. ✅ Push files using git commands above
5. ✅ Test locally with Mininet
6. ✅ Use in your presentation
7. ✅ Share GitHub link with professor

You're done! Your project is now on GitHub and ready to showcase.
