import os
import sqlite3
import torch
import time

DB_PATH = r"D:\Ethnogen_V2\drugbank.db"
P1_05_PATH = r"D:\EthnoGen\discovery_platform\data\P1-05-Drug_disease.txt"
P1_07_PATH = r"D:\EthnoGen\discovery_platform\data\P1-07-Drug-TargetMapping(Sheet1).csv"
P2_01_PATH = r"D:\EthnoGen\discovery_platform\data\P2-01-TTD_uniprot_all.txt"
GRAPH_CACHE_DIR = r"D:\EthnoGen\discovery_platform\data\graph_cache"

def init_tables(conn):
    print("[1] Initializing WAL-compliant tables...")
    cursor = conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL;")
    
    cursor.execute("DROP TABLE IF EXISTS symptom_target_map")
    cursor.execute("DROP TABLE IF EXISTS shard_lookup_registry")
    cursor.execute("DROP TABLE IF EXISTS competitive_benchmarks")

    cursor.execute("""
        CREATE TABLE symptom_target_map (
            symptom TEXT,
            target_protein_uniprot TEXT,
            target_name TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE shard_lookup_registry (
            canonical_smiles TEXT,
            shard_id TEXT,
            internal_index INTEGER
        )
    """)
    
    cursor.execute("""
        CREATE TABLE competitive_benchmarks (
            symptom TEXT,
            approved_drug_name TEXT,
            ttd_drug_id TEXT
        )
    """)
    
    conn.commit()

def parse_ttd_data(conn):
    print("[2] Parsing TTD Target-Disease and UniProt mappings...")
    
    # 1. Map Target ID -> UniProt ID and Target Name
    target_to_uniprot = {}
    target_to_name = {}
    if os.path.exists(P2_01_PATH):
        with open(P2_01_PATH, 'r', encoding='utf-8', errors='ignore') as f:
            current_target = None
            for line in f:
                line = line.strip()
                if line.startswith("TARGETID"):
                    current_target = line.split("\t")[1].strip()
                elif line.startswith("UNIPROID") and current_target:
                    uniprot = line.split("\t")[1].strip()
                    target_to_uniprot[current_target] = uniprot
                elif line.startswith("TARGNAME") and current_target:
                    name = line.split("\t")[1].strip()
                    target_to_name[current_target] = name

    # 2. Map Drug ID -> Target ID
    drug_to_targets = {}
    if os.path.exists(P1_07_PATH):
        with open(P1_07_PATH, 'r', encoding='utf-8', errors='ignore') as f:
            next(f) # skip header
            for line in f:
                line = line.strip()
                if not line: continue
                parts = line.split(",")
                if len(parts) >= 2:
                    tid = parts[0].strip()
                    did = parts[1].strip()
                    if did not in drug_to_targets:
                        drug_to_targets[did] = []
                    drug_to_targets[did].append(tid)

    # 3. Map Drug ID -> Symptom using P1-05-Drug_disease.txt
    rows_to_insert = set() # use set to avoid duplicates
    benchmark_rows = set()
    if os.path.exists(P1_05_PATH):
        with open(P1_05_PATH, 'r', encoding='utf-8', errors='ignore') as f:
            current_drug = None
            current_drug_name = None
            for line in f:
                line = line.strip()
                if not line or line.startswith('#') or line.startswith('-'):
                    continue
                parts = line.split("\t")
                if len(parts) >= 2:
                    key = parts[0].strip()
                    if key == "TTDDRUID":
                        current_drug = parts[1].strip()
                    elif key == "DRUGNAME":
                        current_drug_name = parts[1].strip()
                    elif key == "INDICATI" and current_drug:
                        symptom = parts[1].strip()
                        targets = drug_to_targets.get(current_drug, [])
                        for tid in targets:
                            uniprot = target_to_uniprot.get(tid, "UNKNOWN")
                            tname = target_to_name.get(tid, "UNKNOWN")
                            rows_to_insert.add((symptom, uniprot, tname))
                            
                        status = line.lower()
                        if "approved" in status:
                            benchmark_rows.add((symptom, current_drug_name, current_drug))

    rows_list = list(rows_to_insert)
    bench_list = list(benchmark_rows)
    print(f"    Found {len(rows_list)} symptom-target mapping entries from P1-05.")
    print(f"    Found {len(bench_list)} competitive benchmark entries (Approved).")
    
    cursor = conn.cursor()
    # Clear existing mapping for a fresh run since we dropped table before
    cursor.execute("DELETE FROM symptom_target_map")
    cursor.executemany("""
        INSERT INTO symptom_target_map (symptom, target_protein_uniprot, target_name)
        VALUES (?, ?, ?)
    """, rows_list)
    
    cursor.execute("DELETE FROM competitive_benchmarks")
    cursor.executemany("""
        INSERT INTO competitive_benchmarks (symptom, approved_drug_name, ttd_drug_id)
        VALUES (?, ?, ?)
    """, bench_list)
    
    conn.commit()
    print("    Inserted into symptom_target_map and competitive_benchmarks.")
    return len(rows_list), len(bench_list)

def process_shards(conn):
    print("[3] Iterating through sample of 5 PyTorch shards...")
    cursor = conn.cursor()
    
    shard_files = sorted([f for f in os.listdir(GRAPH_CACHE_DIR) if f.startswith("shard_") and f.endswith(".pt")])
    sample_shards = shard_files[:5]
    
    total_inserted = 0
    for shard_file in sample_shards:
        shard_path = os.path.join(GRAPH_CACHE_DIR, shard_file)
        try:
            shard_data = torch.load(shard_path, map_location='cpu', weights_only=False)
            if isinstance(shard_data, list):
                rows = []
                for idx, item in enumerate(shard_data):
                    smiles = item.get("smiles", "UNKNOWN") if isinstance(item, dict) else "UNKNOWN"
                    rows.append((smiles, shard_file, idx))
                
                cursor.executemany("""
                    INSERT INTO shard_lookup_registry (canonical_smiles, shard_id, internal_index)
                    VALUES (?, ?, ?)
                """, rows)
                total_inserted += len(rows)
                print(f"    Processed {shard_file}: extracted {len(rows)} graph indices.")
        except Exception as e:
            print(f"    [!] Error loading {shard_file}: {e}")
            
    conn.commit()
    print(f"    Total graphs registered from 5 shards: {total_inserted}")
    return total_inserted

def main():
    t_start = time.time()
    print("==================================================")
    print(" EthnoGen Nexus v2.1 — Legacy Bridge Bootstrap")
    print("==================================================\n")
    
    conn = sqlite3.connect(DB_PATH)
    try:
        init_tables(conn)
        ttd_count, bench_count = parse_ttd_data(conn)
        shard_count = process_shards(conn)
        
        print("[4] Executing Relational Validation Query...")
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.symptom, s.target_protein_uniprot, b.approved_drug_name
            FROM symptom_target_map s
            JOIN competitive_benchmarks b ON s.symptom = b.symptom
            WHERE s.target_protein_uniprot != 'UNKNOWN'
            LIMIT 5
        """)
        join_results = cursor.fetchall()
        print("    Sample Join Results (Symptom -> Target -> Approved Drug):")
        for res in join_results:
            print(f"      {res[0][:30]:<30} | {res[1]:<12} | {res[2]}")
        
        t_elapsed = time.time() - t_start
        print("\n==================================================")
        print(" MIGRATION SUMMARY")
        print("==================================================")
        print(f" Symptom-Target Rows   : {ttd_count}")
        print(f" Competitive Benchmarks: {bench_count}")
        print(f" Shard Registry Graphs : {shard_count}")
        print(f" Execution Time        : {t_elapsed:.2f}s")
        print("==================================================")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
