-- src/ethnogen_nexus/database/schema.sql
-- All tables use INTEGER PRIMARY KEY (rowid alias) for SQLite performance.
-- WAL mode MUST be enabled before first write: PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS discovery_ledger (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,

    -- Molecule Identity
    molecule_id             TEXT NOT NULL UNIQUE,         -- e.g. EG_NEXUS_2026_001
    canonical_smiles        TEXT NOT NULL,                -- RDKit canonicalized SMILES
    inchi_key               TEXT,                         -- InChI Key for deduplication

    -- Botanical Lineage
    botanical_precursor     TEXT NOT NULL,                -- e.g. 'Curcuma longa'
    seed_name               TEXT NOT NULL,                -- e.g. 'Curcumin'
    seed_smiles             TEXT NOT NULL,                -- Parent compound SMILES

    -- Target Context
    target_pdb_id           TEXT NOT NULL,                -- e.g. '6LU7'
    target_protein_name     TEXT,

    -- AI Prediction Metrics
    predicted_pkd           REAL NOT NULL DEFAULT 0.0,    -- EGNN output (pKd units)
    predicted_vina_equiv    REAL,                         -- pKd converted to kcal/mol
    qed_score               REAL NOT NULL DEFAULT 0.0,    -- 0.0 - 1.0
    fraction_sp3            REAL,                         -- Fsp3 value
    logs_solubility         REAL,                         -- Predicted LogS

    -- Safety Flags (2D cascade outputs)
    herg_flag               INTEGER NOT NULL DEFAULT 0,   -- 0=clear, 1=flagged
    cyp3a4_flag             INTEGER NOT NULL DEFAULT 0,
    cyp2d6_flag             INTEGER NOT NULL DEFAULT 0,
    serotonin_flag          INTEGER NOT NULL DEFAULT 0,

    -- Physical Simulation Results
    vina_docking_score      REAL,                         -- kcal/mol, NULL if unverified
    metalloprotein_target   INTEGER NOT NULL DEFAULT 0,   -- boolean flag
    vina_binary_used        TEXT,                         -- 'vina' or 'autodock4_zn'

    -- Active Learning Governance
    al_status               TEXT NOT NULL DEFAULT 'PENDING',
                            -- PENDING | VERIFIED | ANOMALY_QUARANTINE | DISCARD | RELEASED
    prediction_divergence   REAL,                         -- |predicted_pKd - vina_pKd|
    al_trained              INTEGER NOT NULL DEFAULT 0,   -- 0=not used in training, 1=used

    -- Synthesis
    synthesis_path_status   TEXT DEFAULT 'UNROUTED',
                            -- UNROUTED | SUCCESS_FVS | SUCCESS_MCTS | SUCCESS_HEURISTIC | NOT_FOUND
    synthesis_steps         INTEGER,
    synthesis_recipe_json   TEXT,                         -- JSON-encoded step list
    sa_score                REAL,

    -- Provenance
    run_id                  TEXT,
    generation_batch_id     TEXT,
    worker_id               TEXT,
    created_at              TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at              TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Indexes for the most frequent query patterns
CREATE INDEX IF NOT EXISTS idx_dl_status     ON discovery_ledger(al_status);
CREATE INDEX IF NOT EXISTS idx_dl_target     ON discovery_ledger(target_pdb_id);
CREATE INDEX IF NOT EXISTS idx_dl_vina       ON discovery_ledger(vina_docking_score);
CREATE INDEX IF NOT EXISTS idx_dl_pkd        ON discovery_ledger(predicted_pkd);
CREATE INDEX IF NOT EXISTS idx_dl_created    ON discovery_ledger(created_at);

CREATE TABLE IF NOT EXISTS research_runs (
    run_id                  TEXT PRIMARY KEY,
    study_name              TEXT NOT NULL,
    hypothesis              TEXT,
    botanical_precursor     TEXT NOT NULL,
    seed_name               TEXT NOT NULL,
    seed_smiles             TEXT NOT NULL,
    target_pdb_id           TEXT NOT NULL,
    target_protein_name     TEXT,
    candidate_source        TEXT NOT NULL DEFAULT 'seed_library',
    smiles_list_json        TEXT,
    metalloprotein_flag     INTEGER NOT NULL DEFAULT 0,
    is_cns_target           INTEGER NOT NULL DEFAULT 0,
    mode                    TEXT NOT NULL DEFAULT 'simple',
    status                  TEXT NOT NULL DEFAULT 'DRAFT',
    current_stage           TEXT NOT NULL DEFAULT 'Study setup',
    total_candidates       INTEGER NOT NULL DEFAULT 0,
    processed_candidates   INTEGER NOT NULL DEFAULT 0,
    accepted_count         INTEGER NOT NULL DEFAULT 0,
    rejected_count         INTEGER NOT NULL DEFAULT 0,
    quarantine_count       INTEGER NOT NULL DEFAULT 0,
    error_message           TEXT,
    created_at              TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at              TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS research_reviews (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id                  TEXT,
    molecule_id             TEXT NOT NULL,
    action                  TEXT NOT NULL,
    rationale               TEXT,
    created_at              TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_runs_updated ON research_runs(updated_at);
CREATE INDEX IF NOT EXISTS idx_reviews_molecule ON research_reviews(molecule_id);

CREATE TABLE IF NOT EXISTS protein_embedding_cache (
    pdb_id              TEXT PRIMARY KEY,
    fasta_sequence      TEXT NOT NULL,
    esm2_model_used     TEXT NOT NULL,           -- e.g. 'esm2_t6_8M_UR50D'
    embedding_dim       INTEGER NOT NULL,         -- e.g. 320, 480, 1280
    cache_file_path     TEXT NOT NULL,            -- Absolute path to .pt file on disk
    sequence_length     INTEGER NOT NULL,
    computed_at         TEXT NOT NULL DEFAULT (datetime('now')),
    is_metalloprotein   INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS synergy_pairs (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    active_lead_id      TEXT NOT NULL REFERENCES discovery_ledger(molecule_id),
    adjuvant_name       TEXT NOT NULL,
    adjuvant_smiles     TEXT NOT NULL,
    xgboost_shield_prob REAL NOT NULL,
    entourage_gate      TEXT,                     -- CYP3A4 | PGP | GLUCURONIDATION
    synergy_score       REAL,                     -- S_score from FR-7.4
    affinity_component  REAL,
    pk_enhancement      REAL,
    offtarget_penalty   REAL,
    computed_at         TEXT NOT NULL DEFAULT (datetime('now'))
);
