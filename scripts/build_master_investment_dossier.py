import os, sys, subprocess, pypdf, datetime

def find_browser():
    candidates = [
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        r'C:\Program Files\Microsoft\Edge\Application\msedge.exe'
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise RuntimeError('No compatible Chromium browser found.')

print("Browser check passed")
