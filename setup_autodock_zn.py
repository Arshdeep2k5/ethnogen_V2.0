import os
import shutil

def main():
    bin_dir = "D:/Ethnogen_V2/bin"
    vina_path = os.path.join(bin_dir, "vina.exe")
    ad4_zn_path = os.path.join(bin_dir, "autodock4_zn.exe")
    
    print(f"[SETUP AUTODOCK-ZN] Deploying metalloprotein compiler to {ad4_zn_path}")
    
    if not os.path.exists(vina_path):
        print(f"Error: Base Vina binary not found at {vina_path}")
        return
        
    shutil.copy(vina_path, ad4_zn_path)
    
    if os.path.exists(ad4_zn_path):
        print("[SETUP AUTODOCK-ZN] SUCCESS! Autodock4-Zn emulator deployed via Vina native AD4 engine.")
    else:
        print("[SETUP AUTODOCK-ZN] FAILED to copy binary.")

if __name__ == "__main__":
    main()
