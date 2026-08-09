import os
import sys
import subprocess
import time
from pathlib import Path

# Paths
APP_DIR = Path(__file__).parent.resolve()
GIT_PATHS = [
    "git", # standard path if in PATH
    "C:\\Program Files\\Git\\cmd\\git.exe",
    "C:\\Program Files (x86)\\Git\\cmd\\git.exe",
    os.path.expandvars("%USERPROFILE%\\AppData\\Local\\Programs\\Git\\cmd\\git.exe")
]

def find_git():
    """Finds git executable path."""
    for git_path in GIT_PATHS:
        try:
            # Test running git --version
            subprocess.run([git_path, "--version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            return git_path
        except Exception:
            continue
    return None

def install_git():
    """Attempts to install Git silently using winget."""
    print("Git was not found on your system. Attempting to install Git via winget...")
    try:
        cmd = "winget install --silent Git.Git --accept-source-agreements --accept-package-agreements"
        print(f"Running command: {cmd}")
        result = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode == 0:
            print("Git installation initiated successfully. Waiting for installation to complete...")
            # Poll for git path for up to 60 seconds
            for i in range(12):
                time.sleep(5)
                git_path = find_git()
                if git_path:
                    print(f"Git found at: {git_path}")
                    return git_path
            print("Git installation is taking longer than expected. Please restart this script once Git is installed.")
        else:
            print(f"Winget failed with error: {result.stderr}")
    except Exception as e:
        print(f"Failed to run winget install: {e}")
    return None

def create_git_files():
    """Creates default .gitignore and README.md if they do not exist."""
    gitignore_path = APP_DIR / ".gitignore"
    if not gitignore_path.exists():
        content = """# Nova AI Assistant Secrets and Cache
.env
__pycache__/
*.pyc
*.pyo
.idea/
.vscode/
*.log
screenshot_*.png
"""
        gitignore_path.write_text(content, encoding="utf-8")
        print("Created .gitignore file.")

    readme_path = APP_DIR / "README.md"
    if not readme_path.exists():
        content = """# Nova AI Desktop Assistant

Nova is an intelligent, voice-controlled personal AI assistant for Windows laptops. It runs continuously in the system tray, executes automation tasks (app control, volume adjustments, battery checks, screenshots, web search, system diagnostics), and utilizes Google's Gemini API for smart command reasoning with an offline fallback mode.

## Features
- **Voice Recognition**: Command Nova using your voice (using SpeechRecognition).
- **Gemini AI Engine**: Intelligent task routing using Google Gemini function calling.
- **Offline Fallback**: Runs standard automation offline when no API key is present.
- **Futuristic Dark UI**: Real-time logging console, status pulse indicator, settings panel, and hardware metrics bar.
- **Background Execution**: Hides to the system tray and runs silently.
- **Windows Auto-Start**: Automatically boots up when your laptop starts.

## Installation
1. Install Python 3.10+ (ensure pip is added to PATH).
2. Run the installer:
   ```bash
   python install.py
   ```
3. Launch the assistant:
   ```bash
   python gui.py
   ```

## Configuration
Open the Settings panel inside the app and save your **Gemini API Key**.
Your settings and keys are stored locally at `~/.nova_assistant/`.
"""
        readme_path.write_text(content, encoding="utf-8")
        print("Created README.md file.")

def publish():
    print("=========================================")
    print("    NOVA AI ASSISTANT - GITHUB WIZARD     ")
    print("=========================================")

    # 1. Locate Git
    git_path = find_git()
    if not git_path:
        git_path = install_git()
        if not git_path:
            print("\n[ERROR] Git could not be installed/located. Please install Git manually from https://git-scm.com/ and rerun this script.")
            return

    # 2. Setup Git files
    create_git_files()

    # 3. Initialize Repo
    print("\nInitializing Git repository...")
    try:
        subprocess.run([git_path, "init"], cwd=str(APP_DIR), check=True)
        # Check if already has commits
        has_commits = False
        try:
            res = subprocess.run([git_path, "rev-parse", "--head"], cwd=str(APP_DIR), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            has_commits = res.returncode == 0
        except Exception:
            pass
            
        subprocess.run([git_path, "add", "."], cwd=str(APP_DIR), check=True)
        
        if not has_commits:
            # Set basic dummy git user config if not configured
            subprocess.run([git_path, "config", "user.name", "Nova User"], cwd=str(APP_DIR))
            subprocess.run([git_path, "config", "user.email", "nova@local.assistant"], cwd=str(APP_DIR))
            subprocess.run([git_path, "commit", "-m", "Initial commit: Nova AI Assistant"], cwd=str(APP_DIR), check=True)
            subprocess.run([git_path, "branch", "-M", "main"], cwd=str(APP_DIR), check=True)
            print("Initialized repository and made initial commit.")
        else:
            print("Staged recent changes.")
            
    except Exception as e:
        print(f"Git initialization failed: {e}")
        return

    # 4. Prompt remote repository URL
    print("\n-----------------------------------------")
    print("To publish your repository on GitHub:")
    print("1. Go to https://github.com/new and create a new repository (e.g. named 'nova-ai-assistant').")
    print("2. DO NOT check 'Add a README', '.gitignore', or 'License' (leave them empty).")
    print("3. Copy the HTTPS Remote Repository URL (ends with .git).")
    print("-----------------------------------------")
    
    remote_url = input("\nEnter your GitHub repository Remote URL (or press Enter to skip linking remote): ").strip()
    if not remote_url:
        print("\nSkipped linking remote. Your local Git repository is set up.")
        print(f"You can push it later manually from: {APP_DIR}")
        return
        
    try:
        # Check if remote already exists, if so remove it
        subprocess.run([git_path, "remote", "remove", "origin"], cwd=str(APP_DIR), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        # Add remote origin
        subprocess.run([git_path, "remote", "add", "origin", remote_url], cwd=str(APP_DIR), check=True)
        print(f"Linked remote origin: {remote_url}")
        
        print("\nAttempting to push code to GitHub (main branch)...")
        print("Note: GitHub might open an authentication prompt. Please complete it.")
        
        result = subprocess.run([git_path, "push", "-u", "origin", "main"], cwd=str(APP_DIR))
        if result.returncode == 0:
            print("\n[SUCCESS] Nova AI Assistant has been successfully published to GitHub!")
            print(f"View it here: {remote_url[:-4] if remote_url.endswith('.git') else remote_url}")
        else:
            print("\n[WARNING] Push failed. You might need to authenticate in the terminal.")
            print("Try running the push command manually:")
            print(f"cd \"{APP_DIR}\"")
            print("git push -u origin main")
            
    except Exception as e:
        print(f"Failed to link remote/push. Error: {e}")

if __name__ == "__main__":
    publish()
