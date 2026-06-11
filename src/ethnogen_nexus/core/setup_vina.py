# src/ethnogen_nexus/core/setup_vina.py
import os
import urllib.request
import zipfile
import shutil

def setup_vina(bin_dir: str = "D:/Ethnogen_V2/bin"):
    """
    Autonomously downloads the AutoDock Vina v1.2.5 Windows binary,
    extracts or saves it to bin_dir as vina.exe. Handles both zip and direct exe.
    """
    print("[SETUP VINA] Starting AutoDock Vina v1.2.5 Windows installation...")
    os.makedirs(bin_dir, exist_ok=True)
    vina_exe_path = os.path.join(bin_dir, "vina.exe")
    
    # Check if vina.exe already exists to avoid redundant download
    if os.path.exists(vina_exe_path):
        print(f"[SETUP VINA] Vina binary already exists at: {vina_exe_path}")
        return True

    # Try downloading the direct exe first since GitHub release assets for Windows
    # are distributed as .exe rather than .zip for 1.2.5.
    exe_url = "https://github.com/ccsb-scripps/AutoDock-Vina/releases/download/v1.2.5/vina_1.2.5_win.exe"
    print(f"[SETUP VINA] Downloading direct Windows executable from: {exe_url}")
    try:
        req = urllib.request.Request(
            exe_url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req) as response, open(vina_exe_path, 'wb') as out_file:
            shutil.copyfileobj(response, out_file)
        print(f"[SETUP VINA] Executable downloaded successfully to: {vina_exe_path}")
        
        # Also download vina_split for completeness
        try:
            split_url = "https://github.com/ccsb-scripps/AutoDock-Vina/releases/download/v1.2.5/vina_split_1.2.5_win.exe"
            split_path = os.path.join(bin_dir, "vina_split.exe")
            req_split = urllib.request.Request(
                split_url,
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            with urllib.request.urlopen(req_split) as response, open(split_path, 'wb') as out_file:
                shutil.copyfileobj(response, out_file)
            print(f"[SETUP VINA] Vina split downloaded to: {split_path}")
        except Exception as e:
            print(f"[SETUP VINA] Non-critical warning: Failed to download vina_split: {e}")
            
        return True
    except Exception as exe_err:
        print(f"[SETUP VINA] Direct exe download failed: {exe_err}. Trying zip backup...")
        
        # Fallback to ZIP download per user's specific link
        zip_url = "https://github.com/ccsb-scripps/AutoDock-Vina/releases/download/v1.2.5/vina_1.2.5_win.zip"
        zip_path = os.path.join(bin_dir, "vina_1.2.5_win.zip")
        try:
            req = urllib.request.Request(
                zip_url, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            with urllib.request.urlopen(req) as response, open(zip_path, 'wb') as out_file:
                shutil.copyfileobj(response, out_file)
            print(f"[SETUP VINA] ZIP downloaded to: {zip_path}")
            
            print(f"[SETUP VINA] Extracting ZIP...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(bin_dir)
            print("[SETUP VINA] Extraction completed.")
            
            # Clean up subdirectory if extracted
            extracted_subdir = os.path.join(bin_dir, "vina_1.2.5_win")
            if os.path.exists(extracted_subdir) and os.path.isdir(extracted_subdir):
                for item in os.listdir(extracted_subdir):
                    s = os.path.join(extracted_subdir, item)
                    d = os.path.join(bin_dir, item)
                    if os.path.exists(d):
                        if os.path.isdir(d):
                            shutil.rmtree(d)
                        else:
                            os.remove(d)
                    shutil.move(s, d)
                try:
                    shutil.rmtree(extracted_subdir)
                except Exception:
                    pass
            
            if os.path.exists(zip_path):
                os.remove(zip_path)
                
            return os.path.exists(vina_exe_path)
        except Exception as zip_err:
            print(f"[SETUP VINA] ERROR: All installation vectors failed. (Zip error: {zip_err})")
            return False

if __name__ == "__main__":
    setup_vina()
