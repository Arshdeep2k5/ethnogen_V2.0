import os
import urllib.request
import json
import re

dirs_to_search = [r'D:\Ethnogen_V2', r'D:\EthnoGen']
results = {}

def get_pdb_metadata(pdb_id):
    try:
        url = f'https://data.rcsb.org/rest/v1/core/entry/{pdb_id.upper()}'
        req = urllib.request.urlopen(url)
        data = json.loads(req.read())
        title = data.get('struct', {}).get('title', '')
        return title
    except Exception as e:
        return 'Unknown'

for d in dirs_to_search:
    if not os.path.exists(d):
        continue
    for root, _, files in os.walk(d):
        if 'venv' in root or '.git' in root or '__pycache__' in root:
            continue
        for f in files:
            if f.lower().endswith('.pdb') or f.lower().endswith('.pdbqt'):
                path = os.path.join(root, f)
                
                pdb_id = None
                m = re.search(r'\b([1-9][A-Za-z0-9]{3})\b', f)
                if m:
                    pdb_id = m.group(1).upper()
                else:
                    try:
                        with open(path, 'r', encoding='utf-8', errors='ignore') as pfile:
                            for line in pfile:
                                if line.startswith('HEADER'):
                                    m2 = re.search(r'([1-9][A-Za-z0-9]{3})$', line.strip())
                                    if m2:
                                        pdb_id = m2.group(1).upper()
                                        break
                                if len(line) > 100 or line.startswith('ATOM'):
                                    break
                    except: pass
                
                meta = 'No PDB ID found'
                if pdb_id:
                    meta = get_pdb_metadata(pdb_id)
                
                if root not in results:
                    results[root] = []
                results[root].append({'file': f, 'path': path, 'pdb_id': pdb_id, 'meta': meta})

print('============================================================')
print('  EthnoGen Target Inventory')
print('============================================================')
for root, items in results.items():
    print(f'\nDirectory: {root}')
    for item in items:
        pid = item['pdb_id'] or 'N/A'
        print(f'  - {item["file"]}')
        print(f'    Path: {item["path"]}')
        print(f'    PDB ID: {pid}')
        print(f'    Category/Title: {item["meta"]}')
