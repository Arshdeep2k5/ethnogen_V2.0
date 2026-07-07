import sqlite3

conn = sqlite3.connect('D:/Ethnogen_V2/drugbank.db')
c = conn.cursor()

# Issue 3: Docking score distribution
print('=== DOCKING SCORE DISTRIBUTION (top 30 most common) ===')
c.execute('SELECT vina_docking_score, COUNT(*) FROM discovery_ledger GROUP BY vina_docking_score ORDER BY COUNT(*) DESC LIMIT 30')
for r in c.fetchall():
    print(f'  {r}')

print('\n=== EXACT -8.5 MOLECULES ===')
c.execute("SELECT molecule_id, seed_name, al_status, synthesis_path_status FROM discovery_ledger WHERE vina_docking_score = -8.5 LIMIT 15")
for r in c.fetchall():
    print(f'  {r}')

print('\n=== DOCKING RANGE STATS ===')
c.execute('SELECT MIN(vina_docking_score), MAX(vina_docking_score), AVG(vina_docking_score) FROM discovery_ledger')
print(f'  Min/Max/Avg: {c.fetchone()}')

print('\n=== SCORE BUCKETS ===')
c.execute("SELECT COUNT(*) FROM discovery_ledger WHERE vina_docking_score = -8.0")
print(f'  Exact -8.0: {c.fetchone()[0]}')
c.execute("SELECT COUNT(*) FROM discovery_ledger WHERE vina_docking_score = -8.5")
print(f'  Exact -8.5: {c.fetchone()[0]}')
c.execute("SELECT COUNT(*) FROM discovery_ledger WHERE vina_docking_score < -8.5")
print(f'  Better than -8.5: {c.fetchone()[0]}')
c.execute("SELECT COUNT(*) FROM discovery_ledger WHERE vina_docking_score BETWEEN -8.49 AND -7.51")
print(f'  Between -8.49 and -7.51: {c.fetchone()[0]}')

print('\n=== TEST_CAND DETAILS ===')
c.execute("SELECT COUNT(*) FROM discovery_ledger WHERE molecule_id LIKE 'TEST_CAND%'")
print(f'  TEST_CAND rows: {c.fetchone()[0]}')
c.execute("SELECT molecule_id, vina_docking_score, qed_score, al_status FROM discovery_ledger WHERE molecule_id LIKE 'TEST_CAND%'")
for r in c.fetchall():
    print(f'  {r}')

# Check what the actual first MSE/training data would be
# from run_master_discovery_sweep or run_generalist_warmup
print('\n=== CHECKING AL TRAINED STATUS ===')
c.execute("SELECT al_trained, COUNT(*) FROM discovery_ledger GROUP BY al_trained")
for r in c.fetchall():
    print(f'  al_trained={r[0]}: {r[1]} molecules')

conn.close()
