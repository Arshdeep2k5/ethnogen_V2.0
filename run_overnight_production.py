import subprocess
import os
import sys
import time

import json

targets = ["6LU7", "5KIR", "1HSG", "4EY7", "5I6X", "5IRZ", "6E3Y", "6X3S"]

def main():
    # Checkpoint configuration
    checkpoint_dir = "checkpoints"
    os.makedirs(checkpoint_dir, exist_ok=True)
    master_checkpoint_path = os.path.join(checkpoint_dir, "master_production_checkpoint.json")

    completed_targets = set()
    if os.path.exists(master_checkpoint_path):
        try:
            with open(master_checkpoint_path, "r", encoding="utf-8") as f:
                completed_targets = set(json.load(f))
                print(f"Loaded master checkpoint: {len(completed_targets)} targets already fully finished.")
        except Exception as e:
            print(f"Failed to load master checkpoint: {e}. Starting fresh.")

    print("================================================================")
    print(" ETHNOGEN NEXUS V2.1 -- MASTER OVERNIGHT PRODUCTION RUN")
    print("================================================================")
    print("Config:")
    print(" - Library: COCONUT (Parallel Seeds)")
    print(" - Scale: 250 seeds x 50 mutations = 12,500 candidates per target")
    print(" - Total Targets: 8")
    print(" - Expected Pipeline Evaluations: 100,000")
    print(" - S-6 Threshold: pKd >= 7.0")
    print(" - S-7 Threshold: Delta G <= -8.0 kcal/mol")
    print(" - Recovery Mode: ENABLED")
    print("================================================================\n")

    for t in targets:
        if t in completed_targets:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Target {t} is already fully completed. Skipping.")
            continue

        print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Launching Production Screen for Target: {t}")
        print(f"----------------------------------------------------------------")
        
        cmd = [
            sys.executable, "run_production_screen.py",
            "--target", f"{t}.pdb",
            "--library", "coconut",
            "--n-seeds", "250",
            "--n-per-seed", "50",
            "--pkd-threshold", "7.0",
            "--vina-threshold", "-8.0"
        ]
        
        # Run the subprocess sequentially
        # Redirecting to sys.stdout ensures the Agent can read it live in the background task
        res = subprocess.run(cmd, stdout=sys.stdout, stderr=sys.stderr)
        
        if res.returncode == 0:
            print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Finished Production Screen for Target: {t} successfully.")
            completed_targets.add(t)
            try:
                with open(master_checkpoint_path, "w", encoding="utf-8") as f:
                    json.dump(list(completed_targets), f, indent=2)
            except Exception as e:
                print(f"Failed to save master checkpoint: {e}")
        else:
            print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Target {t} failed or was interrupted (exit code {res.returncode}). Stopping run.")
            sys.exit(res.returncode)

    print("\n================================================================")
    print(" ALL TARGETS COMPLETED. MASTER RUN FINISHED.")
    print("================================================================")


if __name__ == "__main__":
    main()
