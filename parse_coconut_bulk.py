import os
import sys
import csv
import json
from rdkit import Chem

WORKSPACE = "D:/Ethnogen_V2"
INPUT_CSV = "D:/EthnoGen/coconut_csv_lite-04-2026.csv"
OUTPUT_JSON = os.path.join(WORKSPACE, "src/ethnogen_nexus/data/coconut_phytochemical_inventory.json")

def main():
    print("============================================================")
    print("  EthnoGen Nexus v2.1 — COCONUT Database Bulk Parser")
    print("============================================================")
    
    if not os.path.exists(INPUT_CSV):
        print(f"[ERROR] Input CSV not found: {INPUT_CSV}")
        return 1

    # Extract all matching candidates
    candidates = []
    
    print("[1/3] Parsing CSV chunks and applying filters...")
    with open(INPUT_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i % 100000 == 0 and i > 0:
                print(f"  Processed {i} rows...")
                
            # Filters
            smiles = row.get("canonical_smiles", "").strip()
            if not smiles: continue
            
            # Organic only: must contain Carbon ('C' or 'c')
            if 'C' not in smiles and 'c' not in smiles:
                continue
                
            try:
                np_score = float(row.get("np_likeness", 0))
                mw = float(row.get("molecular_weight", 0))
            except ValueError:
                continue
                
            if np_score < 0.5:
                continue
            if mw > 700:
                continue
                
            # Basic RDKit validation
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                continue
                
            # Canonicalize properly
            canon_smiles = Chem.MolToSmiles(mol)
            
            # Extract basic info
            name = row.get("name", "").strip() or row.get("identifier", "").strip()
            
            # Use botanical_precursor as 'COCONUT Natural Product' or specific name
            candidates.append({
                "seed_name": name,
                "canonical_smiles": canon_smiles,
                "botanical_precursor": "COCONUT Natural Product",
                "np_score": np_score,
                "mw": mw
            })

    print(f"  Passed initial filters: {len(candidates)}")
    
    print("[2/3] Deduplicating and sorting...")
    # Deduplicate by canonical smiles
    unique_candidates = {}
    for cand in candidates:
        smi = cand["canonical_smiles"]
        # If exists, keep the one with the higher NP score
        if smi not in unique_candidates or cand["np_score"] > unique_candidates[smi]["np_score"]:
            unique_candidates[smi] = cand
            
    sorted_candidates = sorted(unique_candidates.values(), key=lambda x: x["np_score"], reverse=True)
    
    top_10k = sorted_candidates[:10000]
    print(f"  Final selected seeds: {len(top_10k)}")
    
    print(f"[3/3] Exporting to {OUTPUT_JSON}...")
    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(top_10k, f, indent=4)
        
    print("Done!")
    return 0

if __name__ == "__main__":
    sys.exit(main())
