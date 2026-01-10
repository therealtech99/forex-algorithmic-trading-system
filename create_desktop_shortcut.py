"""
Create Desktop Shortcut for Trading GUI
Run this script to create a desktop shortcut
"""
import os
import sys
import win32com.client
from pathlib import Path

def create_shortcut():
    """Create desktop shortcut"""
    try:
        # Get paths
        desktop = Path.home() / "Desktop"
        script_path = Path(__file__).parent / "trading_gui.py"
        python_exe = sys.executable
        
        # Create shortcut
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut_path = desktop / "Forex Trading System.lnk"
        shortcut = shell.CreateShortCut(str(shortcut_path))
        
        shortcut.Targetpath = python_exe
        shortcut.Arguments = f'"{script_path}"'
        shortcut.WorkingDirectory = str(script_path.parent)
        shortcut.IconLocation = python_exe
        shortcut.Description = "Forex Algorithmic Trading System"
        
        shortcut.save()
        
        print(f"✓ Desktop shortcut created successfully!")
        print(f"  Location: {shortcut_path}")
        print(f"\nYou can now double-click 'Forex Trading System' on your desktop to launch the app.")
        return True
        
    except ImportError:
        print("Installing pywin32 package...")
        os.system(f"{sys.executable} -m pip install pywin32")
        print("\nPlease run this script again after installation.")
        return False
    except Exception as e:
        print(f"Error creating shortcut: {e}")
        print("\nAlternative: Create a batch file instead?")
        return False

def create_batch_file():
    """Create a batch file as alternative"""
    desktop = Path.home() / "Desktop"
    script_path = Path(__file__).parent / "trading_gui.py"
    python_exe = sys.executable
    
    batch_content = f"""@echo off
cd /d "{script_path.parent}"
"{python_exe}" "{script_path}"
pause
"""
    
    batch_path = desktop / "Forex Trading System.bat"
    with open(batch_path, 'w') as f:
        f.write(batch_content)
    
    print(f"✓ Batch file created successfully!")
    print(f"  Location: {batch_path}")
    print(f"\nDouble-click 'Forex Trading System.bat' on your desktop to launch the app.")
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("Forex Trading System - Desktop Shortcut Creator")
    print("=" * 60)
    print()
    
    # Try to create shortcut
    if not create_shortcut():
        print("\nCreating batch file instead...")
        create_batch_file()

