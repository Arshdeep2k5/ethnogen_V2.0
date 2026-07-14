import os
import json
import argparse
import sys
from ethnogen_nexus.run_discovery import run_pipeline
from ethnogen_nexus.core.errors import SoftFailError, HardStopError

def get_ayurvedic_seeds(json_path: str, limit: int = None) -> list:
    if not os.path.exists(json_path):
        print(f"Error: Could not find seed file at {json_path}")
        return []
        
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    seeds = [(item.get("molecule_name", "Unknown"), item.get("canonical_smiles", "")) 
             for item in data if "canonical_smiles" in item]
             
    if limit:
        seeds = seeds[:limit]
        
    return seeds

def main():
    parser = argparse.ArgumentParser(description="EthnoGen Nexus v2 Batch Screening")
    parser.add_argument("--targets", type=str, nargs="+", required=True, 
                        help="List of target PDB IDs (e.g. 6LU7 7BQY)")
    parser.add_argument("--symptoms", type=str, nargs="+", default=["Anti-viral / Fever"],
                        help="List of symptom contexts corresponding to targets")
    parser.add_argument("--seed_limit", type=int, default=5, 
                        help="Number of Ayurvedic seeds to screen per target")
    parser.add_argument("--batch_size", type=int, default=10, 
                        help="Number of candidates to generate per seed")
    parser.add_argument("--db_path", type=str, default="drugbank.db", 
                        help="SQLite database path")
    
    args = parser.parse_args()
    
    if len(args.targets) != len(args.symptoms):
        if len(args.symptoms) == 1:
            args.symptoms = args.symptoms * len(args.targets)
        else:
            print("Error: Number of targets must match number of symptoms, or provide exactly 1 symptom.")
            sys.exit(1)
            
    ayur_json_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../ayur_phytochemical_inventory.json"))
    seeds = get_ayurvedic_seeds(ayur_json_path, limit=args.seed_limit)
    
    print(f"Loaded {len(seeds)} Ayurvedic seeds for batch screening.")
    print(f"Targets to screen: {args.targets}")
    
    total_verified = 0
    
    for i, target_pdb in enumerate(args.targets):
        symptom = args.symptoms[i]
        
        # Ensure target pdb file is specified correctly
        target_path = target_pdb if target_pdb.endswith(".pdb") else f"{target_pdb}.pdb"
        
        print(f"\n==================================================")
        print(f"Starting Campaign for Target: {target_pdb} ({symptom})")
        print(f"==================================================")
        
        for seed_idx, (seed_name, seed_smiles) in enumerate(seeds):
            print(f"\n--- Screening Seed {seed_idx+1}/{len(seeds)}: {seed_name} ---")
            try:
                verified_mols = run_pipeline(
                    symptom=symptom,
                    target_pdb=target_path,
                    seed_smiles=seed_smiles,
                    db_path=args.db_path,
                    is_cns_target=("Migraine" in symptom or "CNS" in symptom),
                    batch_size=args.batch_size
                )
                total_verified += len(verified_mols)
            except HardStopError as e:
                print(f"[BATCH ERROR] Hard stop encountered on {target_pdb} with {seed_name}: {e}")
                break
            except Exception as e:
                print(f"[BATCH ERROR] Unexpected error: {e}")
                continue
                
    print("\n==================================================")
    print("             BATCH SCREENING COMPLETE             ")
    print(f"         Total Verified Leads Found: {total_verified} ")
    print("==================================================")

if __name__ == "__main__":
    main()
