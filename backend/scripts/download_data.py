"""
Download datasets from Google Drive

Google Drive folder: https://drive.google.com/drive/u/1/folders/1SQv45d8I_XnIUOghkTSZ3OkUk0UzNSAO

This script downloads all files from the provided Google Drive folder.
"""

import os
import requests
from pathlib import Path

# Google Drive folder ID
FOLDER_ID = "1SQv45d8I_XnIUOghkTSZ3OkUk0UzNSAO"

# Output directory
OUTPUT_DIR = Path(__file__).parent.parent / "data" / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def download_google_drive_folder():
    """
    Download files from Google Drive folder.
    
    Note: For public folders, you can use gdown or manual download.
    """
    print("="*70)
    print("DOWNLOADING TAXGPT ASSIGNMENT DATASETS")
    print("="*70)
    print(f"Source: Google Drive folder {FOLDER_ID}")
    print(f"Destination: {OUTPUT_DIR}")
    print()
    
    print("⚠️  MANUAL DOWNLOAD REQUIRED")
    print()
    print("Please follow these steps:")
    print()
    print("1. Open this link in your browser:")
    print(f"   https://drive.google.com/drive/folders/{FOLDER_ID}")
    print()
    print("2. Download all files (CSV, PDF, PPT)")
    print()
    print("3. Move them to this folder:")
    print(f"   {OUTPUT_DIR.absolute()}")
    print()
    print("Expected files:")
    print("   • Financial information (CSV)")
    print("   • Financial reports (PDF)")
    print("   • Financial presentations (PPT)")
    print()
    print("="*70)
    
    # Check if using gdown is possible
    try:
        import gdown
        print("\n✓ gdown is installed. Attempting automatic download...")
        
        # Try to download the folder
        url = f"https://drive.google.com/drive/folders/{FOLDER_ID}"
        output = str(OUTPUT_DIR)
        
        print(f"\nDownloading to: {output}")
        gdown.download_folder(url, output=output, quiet=False, use_cookies=False)
        
        print("\n✅ Download complete!")
        
    except ImportError:
        print("\n💡 TIP: Install gdown for automatic downloads:")
        print("   pip install gdown")
    except Exception as e:
        print(f"\n❌ Automatic download failed: {e}")
        print("\nPlease download manually using the instructions above.")


if __name__ == "__main__":
    download_google_drive_folder()
    
    # List downloaded files
    print("\n" + "="*70)
    print("FILES IN DATA FOLDER:")
    print("="*70)
    
    files = list(OUTPUT_DIR.glob("*"))
    if files:
        for file in files:
            size = file.stat().st_size / (1024 * 1024)  # MB
            print(f"  ✓ {file.name} ({size:.2f} MB)")
    else:
        print("  (empty - please download files manually)")
    
    print("="*70)
