#!/usr/bin/env python3
"""
extract_ayur_seeds.py

Extracts Ayurvedic phytochemical seeds from Dr. Duke's ethnobotanical database (CSVs),
maps them to canonical SMILES strings using a multi-tiered lookup (local sqlite3 drugbank.db,
local JSON cache, and a rate-limited PubChem REST API fallback), and validates them using RDKit.

Author: Arshdeep Singh
Date: 2026-05-22
"""

import os
import csv
import json
import time
import argparse
import sqlite3
import urllib.request
import urllib.error
from typing import Dict, List, Set, Optional

try:
    from rdkit import Chem
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False


# Default configurations
DEFAULT_CSV_DIR = r"D:\EthnoGen\Ayurved files\duke_csvs"
DEFAULT_DB_PATH = r"D:\Ethnogen_V2\drugbank.db"
DEFAULT_OUT_PATH = r"D:\Ethnogen_V2\ayur_phytochemical_inventory.json"
CACHE_PATH = r"D:\Ethnogen_V2\pubchem_cache.json"

# Known Ayurvedic Genera (case-insensitive)
AYURVEDIC_GENERA = {
    "Curcuma", "Withania", "Piper", "Zingiber", "Azadirachta",
    "Tinospora", "Ocimum", "Bacopa", "Terminalia", "Glycyrrhiza", 
    "Centella", "Commiphora", "Asparagus", "Adhatoda"
}

# Exclusion list of common non-drug-like/inorganic/macronutrient items to skip
EXCLUSION_LIST = {
    "ash", "water", "calcium", "potassium", "iron", "sodium", "magnesium", "zinc", 
    "copper", "aluminum", "nitrogen", "oxygen", "fat", "fiber", "protein", 
    "carbohydrates", "moisture", "calories", "phosphorus", "manganese", 
    "selenium", "lead", "cadmium", "arsenic", "mercury", "starch", "sugar", 
    "dietary fiber", "crude fiber", "lipids", "energy", "total lipid", 
    "pectin", "hemicellulose", "cellulose", "lignin", "wax", "mucilage", "gum"
}


def parse_args():
    parser = argparse.ArgumentParser(description="Extract Ayurvedic phytochemical seeds.")
    parser.add_argument("--csv-dir", default=DEFAULT_CSV_DIR, help="Path to Duke CSVs directory")
    parser.add_argument("--db-path", default=DEFAULT_DB_PATH, help="Path to drugbank.db sqlite database")
    parser.add_argument("--out-path", default=DEFAULT_OUT_PATH, help="Path to save output JSON inventory")
    parser.add_argument("--test", action="store_true", help="Run in test mode on first 10 compounds")
    parser.add_argument("--no-api", action="store_true", help="Disable PubChem REST API lookup fallback")
    return parser.parse_args()


def load_cache() -> Dict[str, str]:
    """Load the persistent local PubChem SMILES cache."""
    if os.path.exists(CACHE_PATH):
        try:
            with open(CACHE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[WARN] Failed to load cache from {CACHE_PATH}: {e}")
    return {}


def save_cache(cache: Dict[str, str]):
    """Save the persistent local PubChem SMILES cache."""
    try:
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=2)
    except Exception as e:
        print(f"[WARN] Failed to save cache to {CACHE_PATH}: {e}")


def is_valid_organic_smiles(smiles: str) -> bool:
    """Validate SMILES string using RDKit to ensure it's valid and organic."""
    if not smiles:
        return False
    if not RDKIT_AVAILABLE:
        # Fallback if RDKit is not available: basic checks
        return "C" in smiles or "c" in smiles
        
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return False
            
        # Ensure it contains carbon (is organic)
        has_carbon = any(atom.GetSymbol() == "C" for atom in mol.GetAtoms())
        return has_carbon
    except Exception:
        return False


def get_canonical_smiles_from_pubchem(name_or_cas: str) -> Optional[str]:
    """Query PubChem REST API to retrieve Canonical SMILES for a given chemical name or CAS."""
    # Clean the name to make it URL-safe
    encoded_query = urllib.parse.quote(name_or_cas.strip())
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{encoded_query}/property/CanonicalSMILES/JSON"
    
    headers = {"User-Agent": "EthnoGenNexus/2.1 (AntiGravity AI BioChem Agent)"}
    req = urllib.request.Request(url, headers=headers)
    
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
            properties = data.get("PropertyTable", {}).get("Properties", [])
            if properties:
                prop = properties[0]
                # Match any key containing 'smiles' case-insensitively (e.g. CanonicalSMILES or ConnectivitySMILES)
                smiles_key = next((k for k in prop.keys() if "smiles" in k.lower()), None)
                if smiles_key:
                    return prop[smiles_key]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            # 404 is common for niche/complex phytochemical names
            return None
        print(f"[API ERROR] HTTP {e.code} for query '{name_or_cas}': {e.reason}")
    except Exception as e:
        print(f"[API ERROR] Unexpected error for query '{name_or_cas}': {e}")
        
    return None


def main():
    args = parse_args()
    
    print("=" * 60)
    print("      ETHNOGEN NEXUS V2.1 - AYURVEDIC SEED EXTRACTOR      ")
    print("=" * 60)
    print(f"Duke CSV Directory : {args.csv_dir}")
    print(f"SQLite DB Path     : {args.db_path}")
    print(f"Output Inventory   : {args.out_path}")
    print(f"Test Mode          : {'ENABLED (First 10 matches only)' if args.test else 'DISABLED'}")
    print(f"RDKit Validation   : {'ENABLED' if RDKIT_AVAILABLE else 'DISABLED (Fallback basic checks)'}")
    print("-" * 60)

    # Validate directory existence
    if not os.path.isdir(args.csv_dir):
        print(f"[ERROR] CSV directory does not exist: {args.csv_dir}")
        return

    if not os.path.exists(args.db_path):
        print(f"[ERROR] Database drugbank.db not found at: {args.db_path}")
        return

    # Load local persistent cache
    smiles_cache = load_cache()
    print(f"Loaded {len(smiles_cache)} resolved SMILES from local cache.")

    # 1. Load Taxonomic names from FNFTAX.csv to identify FNFNUMs for Ayurvedic Genera
    fnftax_path = os.path.join(args.csv_dir, "FNFTAX.csv")
    if not os.path.exists(fnftax_path):
        print(f"[ERROR] FNFTAX.csv not found at: {fnftax_path}")
        return

    print("[Step 1/5] Identifying Ayurvedic plant species and FNFNUMs...")
    ayur_fnfnums = {}  # FNFNUM -> {"genus": str, "taxon": str}
    with open(fnftax_path, mode="r", encoding="latin1") as f:
        reader = csv.DictReader(f)
        for row in reader:
            genus = row.get("GENUS", "").strip()
            # Case-insensitive genus matching
            matched_genus = next((g for g in AYURVEDIC_GENERA if g.lower() == genus.lower()), None)
            if matched_genus:
                fnfnum = row.get("FNFNUM", "").strip()
                taxon = row.get("TAXON", "").strip()
                if fnfnum:
                    ayur_fnfnums[fnfnum] = {"genus": matched_genus, "taxon": taxon}

    print(f"Found {len(ayur_fnfnums)} Ayurvedic taxons representing genera: {', '.join(AYURVEDIC_GENERA)}")

    # 2. Load Common names from COMMON_NAMES.csv to aggregate english/common names
    common_names_path = os.path.join(args.csv_dir, "COMMON_NAMES.csv")
    fnfnum_to_common = {}  # FNFNUM -> List[str]
    if os.path.exists(common_names_path):
        print("[Step 2/5] Compiling common names from COMMON_NAMES.csv...")
        with open(common_names_path, mode="r", encoding="latin1") as f:
            reader = csv.DictReader(f)
            for row in reader:
                fnfnum = row.get("FNFNUM", "").strip()
                cnnam = row.get("CNNAM", "").strip()
                if fnfnum in ayur_fnfnums and cnnam:
                    if fnfnum not in fnfnum_to_common:
                        fnfnum_to_common[fnfnum] = []
                    fnfnum_to_common[fnfnum].append(cnnam)

    # 3. Load CAS numbers from CHEMICALS.csv
    chemicals_path = os.path.join(args.csv_dir, "CHEMICALS.csv")
    chem_to_cas = {}  # CHEM -> CASNUM
    if os.path.exists(chemicals_path):
        print("[Step 3/5] Mapping chemical structures to CAS numbers...")
        with open(chemicals_path, mode="r", encoding="latin1") as f:
            reader = csv.DictReader(f)
            for row in reader:
                chem = row.get("CHEM", "").strip()
                cas = row.get("CASNUM", "").strip()
                if chem and cas:
                    chem_to_cas[chem] = cas

    # 4. Read FARMACY.csv to find phytochemical occurrences in our targeted plants
    farmacy_path = os.path.join(args.csv_dir, "FARMACY.csv")
    if not os.path.exists(farmacy_path):
        print(f"[ERROR] FARMACY.csv not found at: {farmacy_path}")
        return

    print("[Step 4/5] Reading FARMACY.csv & gathering Ayurvedic seed phytochemicals...")
    ayur_compounds = {}  # Unique CHEM -> List[botanical_precursor]
    with open(farmacy_path, mode="r", encoding="latin1") as f:
        reader = csv.DictReader(f)
        for row in reader:
            fnfnum = row.get("FNFNUM", "").strip()
            if fnfnum in ayur_fnfnums:
                chem = row.get("CHEM", "").strip()
                if not chem:
                    continue
                
                # Check exclusion list (lower case check)
                if chem.lower() in EXCLUSION_LIST:
                    continue
                
                taxon_info = ayur_fnfnums[fnfnum]
                taxon_name = taxon_info["taxon"]
                
                # Get the common name if available, to make the botanical description richer
                common_list = fnfnum_to_common.get(fnfnum, [])
                precursor_desc = taxon_name
                if common_list:
                    precursor_desc += f" ({', '.join(common_list[:2])})"
                
                if chem not in ayur_compounds:
                    ayur_compounds[chem] = set()
                ayur_compounds[chem].add(precursor_desc)

    # Convert sets to sorted lists of precursors
    ayur_compounds = {chem: sorted(list(precursors)) for chem, precursors in ayur_compounds.items()}
    print(f"Identified {len(ayur_compounds)} unique phytochemical candidates after exclusion list filtering.")

    # 5. Multi-tiered SMILES Resolution & Validation
    print("[Step 5/5] Resolving and validating canonical SMILES strings (Multi-Tiered)...")
    
    conn = sqlite3.connect(args.db_path)
    cursor = conn.cursor()

    stats = {
        "local_db": 0,
        "local_cache": 0,
        "api_pubchem": 0,
        "unresolved": 0,
        "invalid_smiles": 0,
        "total_processed": 0
    }

    inventory = []
    
    # Sort chemical names for deterministic processing
    chems_to_process = sorted(list(ayur_compounds.keys()))
    if args.test:
        chems_to_process = chems_to_process[:15]  # Take 15 to get 10 valid ones
        print(f"[TEST MODE] Limiting execution to first {len(chems_to_process)} compounds.")

    cache_dirty = False
    api_call_count = 0

    for idx, chem in enumerate(chems_to_process, 1):
        if args.test and len(inventory) >= 10:
            break
            
        stats["total_processed"] += 1
        cas = chem_to_cas.get(chem, "")
        precursors = ", ".join(ayur_compounds[chem])
        
        smiles = None
        source = None
        
        # --- Tier 1: Local SQLite DB Lookup ---
        # A. Query ayur_phytochemicals by compound name
        cursor.execute("SELECT smiles FROM ayur_phytochemicals WHERE UPPER(compound_name) = ? AND smiles IS NOT NULL AND smiles != '' LIMIT 1;", (chem.upper(),))
        res = cursor.fetchone()
        if res:
            smiles = res[0]
            source = "local_db"
            stats["local_db"] += 1
            
        # B. Query drugs by name
        if not smiles:
            cursor.execute("SELECT smiles FROM drugs WHERE UPPER(name) = ? AND smiles IS NOT NULL AND smiles != '' LIMIT 1;", (chem.upper(),))
            res = cursor.fetchone()
            if res:
                smiles = res[0]
                source = "local_db"
                stats["local_db"] += 1
                
        # C. Query drugs by CAS number if available
        if not smiles and cas:
            cursor.execute("SELECT smiles FROM drugs WHERE cas_number = ? AND smiles IS NOT NULL AND smiles != '' LIMIT 1;", (cas,))
            res = cursor.fetchone()
            if res:
                smiles = res[0]
                source = "local_db"
                stats["local_db"] += 1

        # --- Tier 2: Local Persistent Cache Lookup ---
        if not smiles:
            if chem.upper() in smiles_cache:
                smiles = smiles_cache[chem.upper()]
                source = "local_cache"
                stats["local_cache"] += 1
            elif cas and cas in smiles_cache:
                smiles = smiles_cache[cas]
                source = "local_cache"
                stats["local_cache"] += 1

        # --- Tier 3: PubChem REST API Fallback ---
        if not smiles and not args.no_api:
            # First try by CAS number as it is highly specific
            if cas:
                print(f"[{idx}/{len(chems_to_process)}] Fetching API by CAS for {chem} (CAS: {cas})...")
                time.sleep(0.25)  # Strict rate limiting
                smiles = get_canonical_smiles_from_pubchem(cas)
                api_call_count += 1
                if smiles:
                    source = "api_pubchem"
                    smiles_cache[cas] = smiles
                    smiles_cache[chem.upper()] = smiles
                    cache_dirty = True
                    stats["api_pubchem"] += 1

            # Fallback to name-based lookup
            if not smiles:
                print(f"[{idx}/{len(chems_to_process)}] Fetching API by Name for {chem}...")
                time.sleep(0.25)  # Strict rate limiting
                smiles = get_canonical_smiles_from_pubchem(chem)
                api_call_count += 1
                if smiles:
                    source = "api_pubchem"
                    smiles_cache[chem.upper()] = smiles
                    cache_dirty = True
                    stats["api_pubchem"] += 1

        # --- Post-Processing & RDKit Validation ---
        if smiles:
            # Ensure SMILES is a valid, organic structure
            if is_valid_organic_smiles(smiles):
                inventory.append({
                    "seed_name": chem,
                    "botanical_precursor": precursors,
                    "canonical_smiles": smiles
                })
                # If resolved via API, log successful extraction
                if source == "api_pubchem":
                    print(f"  --> [SUCCESS] Resolved '{chem}' via API -> {smiles[:40]}...")
            else:
                stats["invalid_smiles"] += 1
                if source == "api_pubchem":
                    print(f"  --> [REJECTED] Inorganic or chemically invalid SMILES for '{chem}'")
        else:
            stats["unresolved"] += 1

    # Save cache if updated
    if cache_dirty:
        save_cache(smiles_cache)
        print(f"Saved updated lookup cache to {CACHE_PATH}.")

    conn.close()

    # Save output inventory
    try:
        with open(args.out_path, "w", encoding="utf-8") as f:
            json.dump(inventory, f, indent=2)
        print(f"\n[SUCCESS] Exported {len(inventory)} validated seed records to: {args.out_path}")
    except Exception as e:
        print(f"[ERROR] Failed to save inventory to {args.out_path}: {e}")

    # Display execution summary
    print("\n" + "=" * 60)
    print("                   MIGRATION SUMMARY                    ")
    print("=" * 60)
    print(f"Total Unique Candidates Evaluated : {stats['total_processed']}")
    print(f"  - Resolved via Local SQLite DB  : {stats['local_db']}")
    print(f"  - Resolved via Local JSON Cache : {stats['local_cache']}")
    print(f"  - Resolved via PubChem REST API: {stats['api_pubchem']}")
    print(f"  - Unresolved (No structure)     : {stats['unresolved']}")
    print(f"  - Rejected (Inorganic/Invalid)  : {stats['invalid_smiles']}")
    print(f"Total Valid Seeds Exported        : {len(inventory)}")
    print(f"Total API Calls Dispatched        : {api_call_count}")
    print("=" * 60)


if __name__ == "__main__":
    main()
