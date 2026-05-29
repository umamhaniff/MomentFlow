import os
import subprocess
import customtkinter

# Get customtkinter path
ctk_path = os.path.dirname(customtkinter.__file__)

# Prepare assets to include
# Format: '--add-data=SOURCE;DEST_FOLDER' (Windows uses semicolon)
assets = [
    f'--add-data={ctk_path}{os.pathsep}customtkinter/',
    f'--add-data=assets/placeholder.png{os.pathsep}assets',
    f'--add-data=assets/icon.ico{os.pathsep}assets'
]

# Prepare PyInstaller command
cmd = [
    'pyinstaller',
    '--noconfirm',
    '--onefile',
    '--windowed',
    *assets,
    '--icon=assets/icon.ico',
    '--name=MomentFlow',
    'src/main.py'
]

# Check if icon exists first
if not os.path.exists("assets/icon.ico"):
    print("WARNING: assets/icon.ico not found! Build will use default icon.")
    # Remove icon assets if not found to avoid PyInstaller error
    cmd = [arg for arg in cmd if 'icon.ico' not in arg]

if not os.path.exists("assets/placeholder.png"):
    print("WARNING: assets/placeholder.png not found!")
    cmd = [arg for arg in cmd if 'placeholder.png' not in arg]

print(f"Building with command: {' '.join(cmd)}")
subprocess.run(cmd)
