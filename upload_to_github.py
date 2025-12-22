#!/usr/bin/env python3
"""
Script to upload files to GitHub repository
"""
import os
import base64
import requests
import json
from pathlib import Path

# GitHub configuration
GITHUB_USERNAME = "felipenjaneiro-ctrl"
REPO_NAME = "agrimacro-engine"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")  # You need to set this

if not GITHUB_TOKEN:
    print("ERROR: GITHUB_TOKEN environment variable not set!")
    print("Please set: export GITHUB_TOKEN=your_github_token")
    exit(1)

BASE_URL = f"https://api.github.com/repos/{GITHUB_USERNAME}/{REPO_NAME}/contents"
HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}

def upload_file(file_path, github_path):
    """Upload a single file to GitHub"""
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
        
        # Encode content to base64
        encoded_content = base64.b64encode(content).decode('utf-8')
        
        # Prepare the data
        data = {
            "message": f"Add {github_path}",
            "content": encoded_content,
            "branch": "main"
        }
        
        # Upload
        url = f"{BASE_URL}/{github_path}"
        response = requests.put(url, headers=HEADERS, json=data)
        
        if response.status_code in [201, 200]:
            print(f"✅ Uploaded: {github_path}")
            return True
        else:
            print(f"❌ Failed to upload {github_path}: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error uploading {github_path}: {str(e)}")
        return False

def upload_directory(local_dir, github_dir=""):
    """Recursively upload directory to GitHub"""
    for item in Path(local_dir).iterdir():
        if item.name.startswith('.') or item.name in ['__pycache__', 'venv', 'output', 'data', 'logs']:
            continue
        
        if item.is_file():
            github_path = f"{github_dir}/{item.name}".lstrip('/')
            upload_file(str(item), github_path)
        elif item.is_dir():
            new_github_dir = f"{github_dir}/{item.name}".lstrip('/')
            upload_directory(str(item), new_github_dir)

# Main execution
if __name__ == "__main__":
    print("Starting upload to GitHub...")
    upload_directory("/tmp")
    print("Upload complete!")
