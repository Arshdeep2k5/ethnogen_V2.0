import collections.abc
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# Initialize presentation
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

# Colors
BG_COLOR = RGBColor(0x1B, 0x28, 0x38)
TEXT_COLOR = RGBColor(0xFF, 0xFF, 0xFF)
SEC_TEXT_COLOR = RGBColor(0xB0, 0xB0, 0xB0)
ACCENT_TEAL = RGBColor(0x00, 0xB4, 0xD8)
ACCENT_ORANGE = RGBColor(0xFF, 0x6B, 0x35)

def apply_bg(slide):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG_COLOR

def add_title(slide, text, color=ACCENT_TEAL):
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(12.333), Inches(1.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = 'Calibri Light'
    p.font.size = Pt(32)
    p.font.color.rgb = color
    p.alignment = PP_ALIGN.CENTER

def add_text_box(slide, text_lines, left, top, width, height, font_size=16, is_code=False, font_color=TEXT_COLOR):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    if is_code:
        tb.fill.solid()
        tb.fill.fore_color.rgb = RGBColor(0x10, 0x18, 0x24) # Darker box for code
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(text_lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = 'Consolas' if is_code else 'Calibri'
        p.font.size = Pt(font_size)
        
        # Simple highlight logic
        if not is_code and ('Highlight:' in line or 'Highlight box:' in line or '(highlight)' in line):
            p.font.color.rgb = ACCENT_ORANGE
        elif '→' in line:
            p.font.color.rgb = SEC_TEXT_COLOR
        else:
            p.font.color.rgb = font_color

        if not is_code and (line.startswith('•') or line.startswith('-')):
            p.level = 0 if line.startswith('•') else 1

def add_table_data(slide, table_data, left, top, width, height):
    rows = len(table_data)
    cols = len(table_data[0]) if rows > 0 else 0
    shape = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(width), Inches(height))
    table = shape.table
    for r_idx, row in enumerate(table_data):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.text = str(val)
            for p in cell.text_frame.paragraphs:
                p.font.name = 'Calibri'
                p.font.size = Pt(14)
                p.font.color.rgb = TEXT_COLOR
                if r_idx == 0:
                    p.font.color.rgb = ACCENT_TEAL
    return table

def new_slide(title):
    slide = prs.slides.add_slide(blank_layout)
    apply_bg(slide)
    add_title(slide, title)
    return slide

# SLIDE 1: TITLE
s1 = prs.slides.add_slide(blank_layout)
apply_bg(s1)
tb1 = s1.shapes.add_textbox(Inches(1), Inches(2), Inches(11.333), Inches(2))
p1 = tb1.text_frame.paragraphs[0]
p1.text = "EthnoGen: Resource-Constrained Computational Drug Discovery from Ethnobotanical Libraries"
p1.font.name = 'Calibri Light'
p1.font.size = Pt(36)
p1.font.color.rgb = ACCENT_TEAL
p1.alignment = PP_ALIGN.CENTER

tb2 = s1.shapes.add_textbox(Inches(1), Inches(3.5), Inches(11.333), Inches(1.5))
p2 = tb2.text_frame.paragraphs[0]
p2.text = "with Stable EGNN — Preventing Representation Collapse in 3D Protein-Ligand Prediction"
p2.font.name = 'Calibri'
p2.font.size = Pt(24)
p2.font.color.rgb = TEXT_COLOR
p2.alignment = PP_ALIGN.CENTER

tb3 = s1.shapes.add_textbox(Inches(1), Inches(5.5), Inches(11.333), Inches(1))
tf3 = tb3.text_frame
p3 = tf3.paragraphs[0]
p3.text = "Arshdeep Singh | Major Project | October 2026\nTwo Companion Research Papers"
p3.font.name = 'Calibri'
p3.font.size = Pt(18)
p3.font.color.rgb = SEC_TEXT_COLOR
p3.alignment = PP_ALIGN.CENTER

# SLIDE 2
s2 = new_slide("Why This Matters")
add_text_box(s2, [
    "• 40%+ of FDA-approved drugs derive from natural products",
    "• Traditional medicine (Ayurveda) encodes centuries of empirical knowledge",
    "• BUT: Screening large natural-product libraries is computationally prohibitive",
    "  - Physical docking: ~18 seconds per molecule",
    "  - Full library of thousands → days on expensive GPU clusters",
    "• OUR GOAL: Make drug discovery accessible on a regular laptop",
    "  - Intel i5 + NVIDIA MX250 (2GB VRAM)"
], 1, 2, 11, 4.5, font_size=20)

# SLIDE 3
s3 = new_slide("Two Companion Papers")
add_text_box(s3, [
    "Paper 1:",
    "Title: Distance-Masked E(3)-Equivariant Message Passing for Protein-Ligand Affinity Prediction...",
    "Focus: Why do 3D GNNs fail? → Representation Collapse",
    "Target: IJCNN 2027 / IEEE TNNLS"
], 1, 2.5, 5.5, 3, font_size=18)
add_text_box(s3, [
    "Paper 2:",
    "Title: EthnoGen: A Resource-Constrained Closed-Loop Pipeline for Natural-Product Virtual Screening...",
    "Focus: Complete drug discovery pipeline on commodity hardware",
    "Connection: Uses Stable EGNN as Stage S-6 scoring engine"
], 7, 2.5, 5.5, 3, font_size=18)

# SLIDE 4
s4 = new_slide("Key Contributions")
add_text_box(s4, [
    "• Discovered & quantified representation collapse in 3D protein-ligand GNNs",
    "• Designed Stable EGNN — 119K-parameter SE(3)-equivariant architecture",
    "• Built EthnoGen — 8-stage pipeline running on a laptop",
    "• Created leak-free benchmark (double-disjoint split, PDBbind v2020)",
    "• Implemented active learning for model self-improvement",
    "• Curated 839 Ayurvedic phytochemicals from 167 plant sources"
], 1.5, 2, 10.333, 4, font_size=22)

# SLIDE 5
s5 = new_slide("The Problem: Representation Collapse")
add_text_box(s5, [
    "• Protein-ligand binding prediction needs 3D Graph Neural Networks",
    "• Size mismatch: Ligand ~20-50 atoms vs Pocket hundreds-thousands atoms",
    "• Dense cross-attention → global averaging operator",
    "• All node embeddings collapse to nearly identical vectors",
    "",
    "Highlight box:",
    "  Effective rank: 8.78 → 3.62",
    "  Cosine similarity: 0.9975",
    "  Model becomes a 'dead ligand predictor'"
], 1, 1.5, 11, 5, font_size=20)

# SLIDE 6
s6 = new_slide("Distance-Masked Cross-Attention")
add_text_box(s6, [
    "• Real molecular interactions are LOCAL: H-bonds, van der Waals ≤ 5 Å",
    "• Binary mask: M_ij = 1 if ||x_i - x_j|| ≤ 5.0 Å",
    "• Each ligand atom only sees its local contact microenvironment",
    "• Reduces edges: thousands → ~421 pairs/complex (also faster!)",
    "",
    "Result highlight:",
    "  Rank restored: 8.78",
    "  Cosine similarity: 0.9545 (healthy diversity)"
], 1, 1.5, 11, 5, font_size=20)

# SLIDE 7
s7 = new_slide("Stable EGNN Architecture")
add_text_box(s7, [
    "• LIGAND BRANCH: 3D molecular graph → 9-dim atomic features + 3D coords → 3 SE(3)-equivariant layers → node states h_i",
    "• PROTEIN BRANCH: Pocket point cloud → 9-dim element features → Linear encoder → states g_k",
    "• CROSS-MODAL: Distance-masked interaction (only pairs within 5 Å)",
    "• READOUT: Global mean pooling → Affinity head (64→32→1) → predicted pKd",
    "",
    "Highlight:",
    "  119,809 trainable parameters",
    "  SE(3) invariant: Δ ≈ 10⁻⁶ under rotation/translation",
    "  99.6% of test complexes within 10⁻⁴"
], 0.5, 1.5, 12.333, 5, font_size=18)

# SLIDE 8
s8 = new_slide("Leak-Free Benchmark: Double-Disjoint Split")
add_text_box(s8, [
    "• Standard splits leak via similar proteins & similar molecules",
    "• Our approach:",
    "  1. Cluster proteins by sequence similarity (90% k-mer → 1,510 groups)",
    "  2. Partition ligands by Murcko scaffolds (2,016 unique scaffolds)",
    "  3. Build bipartite graph → 388 connected components",
    "  4. Split components: 3,712 / 464 / 465 (train/val/test)",
    "• ZERO overlap in proteins OR scaffolds between splits",
    "• Dataset: PDBbind v2020 refined (4,641 usable from 5,316)"
], 1, 1.5, 11.333, 5, font_size=18)

# SLIDE 9
s9 = new_slide("Benchmark Results (Double-Disjoint, N=465)")
data9 = [
    ["Model", "MAE↓", "Pearson r↑", "R²↑"],
    ["Mean Predictor", "1.4114", "—", "-0.007"],
    ["Morgan + Ridge", "2.0939", "0.148", "-1.310"],
    ["Morgan + MLP", "1.6649", "0.284", "-0.425"],
    ["Pocket-only MLP", "1.4029", "-0.041", "-0.010"],
    ["Simple 2D GNN", "1.3860", "0.192", "0.031"],
    ["Ligand-only StableEGNN", "1.3358", "0.253", "0.047"],
    ["No-interaction StableEGNN", "1.3281", "0.290", "0.059"],
    ["Contact Random Forest", "1.2654", "0.461", "0.161  (highlight)"],
    ["StableEGNN (3-seed)", "1.3067±0.02", "0.349±0.04", "0.091±0.05"]
]
add_table_data(s9, data9, 1, 1.5, 11, 4.5)
add_text_box(s9, ["Note: StableEGNN beats all neural baselines; Contact RF remains strongest overall — transparent reporting"], 1, 6.2, 11, 1, font_size=14)

# SLIDE 10
s10 = new_slide("Generalization Gradient")
data10 = [
    ["Split Type", "MAE", "Pearson r", "R²"],
    ["Random", "1.2070", "0.5745", "0.3272"],
    ["Protein-disjoint", "1.2271", "0.4916", "0.2389"],
    ["Scaffold-disjoint", "1.3384", "0.4335", "0.1456"],
    ["Double-disjoint", "1.2843", "0.3920", "0.1394"]
]
add_table_data(s10, data10, 2, 1.5, 9, 3)
add_text_box(s10, ["Highlight: Monotonic decline proves random splits massively overestimate performance"], 1, 5, 11, 1, font_size=16)

# SLIDE 11
s11 = new_slide("Physical Controls & Robustness")
data11 = [
    ["Condition", "MAE", "Pearson r", "Mean Δ"],
    ["Normal (Baseline)", "1.2843", "0.3920", "0.0000"],
    ["Noise σ=0.1 Å", "1.3257", "0.3734", "0.3150"],
    ["Noise σ=0.5 Å", "2.9100", "0.2434", "2.6526"],
    ["Noise σ=1.0 Å", "7.1979", "0.1304", "7.0402"],
    ["Noise σ=2.0 Å", "11.1020", "0.0810", "10.9442"],
    ["SE(3) Transform", "1.2843", "0.3920", "0.00002"],
    ["Random Features", "1.4624", "0.1258", "0.7542"]
]
add_table_data(s11, data11, 1, 1.3, 11, 3.5)
add_text_box(s11, ["• SE(3) invariance confirmed (Δ ≈ 10⁻⁵)", "• Model genuinely uses 3D structure, not shortcuts", "• Monotonic degradation with noise proves coordinate sensitivity"], 1, 5.2, 11, 1.5, font_size=16)

# SLIDE 12
s12 = new_slide("EthnoGen: The Complete Pipeline")
add_text_box(s12, [
    "• S-0: Candidate generation (PhytoFormer / Ayurvedic seed library)",
    "• S-1 to S-4.5: CPU firewall gates (PAINS, QED, hERG, CYP, 5-HT, ESOL)",
    "  - Milliseconds each — eliminates ~85% of candidates",
    "• S-5: 3D pocket-constrained conformation (ETKDGv3)",
    "• S-6: StableEGNN affinity prediction (GPU)",
    "• S-7: AutoDock Vina physical docking (most expensive)",
    "• S-8: Synthetic accessibility check",
    "• Discovery ledger (SQLite) + Active learning feedback",
    "",
    "Highlight: Compute is the scarcest resource — cheap filters first"
], 1, 1.5, 11, 5.5, font_size=18)

# SLIDE 13
s13 = new_slide("CPU Firewall Gates (S-0 to S-4.5)")
data13 = [
    ["Stage", "Filter", "Threshold", "What it catches"],
    ["S-1", "PAINS", "RDKit FilterCatalog", "Reactive compounds, false hits"],
    ["S-2", "QED", "≥ 0.50", "Non-drug-like molecules"],
    ["S-3", "hERG/CYP", "P_block ≤ 0.70", "Cardiotoxic compounds"],
    ["S-4", "5-HT2B", "P_cross ≤ 0.65", "Neuro off-target risks"],
    ["S-4.5", "ESOL", "LogS ≥ -5.0", "Insoluble compounds"]
]
add_table_data(s13, data13, 0.5, 1.5, 12.333, 3.5)
add_text_box(s13, ["Note: All CPU-only, <1ms each — no GPU required"], 1, 5.5, 11, 1, font_size=16)

# SLIDE 14
s14 = new_slide("3D Stages (S-5 to S-7)")
add_text_box(s14, [
    "• S-5: 3D Conformer Generation",
    "  - RDKit ETKDGv3 with 1.8 Å pocket steric clash boundary",
    "  - Fallback minimization for unphysical geometries",
    "• S-6: StableEGNN Affinity Prediction",
    "  - This is where Paper 1 plugs into Paper 2",
    "  - ESM-2 protein embeddings: CPU preprocessing (saves VRAM)",
    "  - GPU inference: ~2.8ms per molecule on MX250",
    "  - Gate: pKd ≥ 5.5",
    "• S-7: AutoDock Vina Physical Docking",
    "  - Confirms binding: ΔG ≤ -6.5 kcal/mol",
    "  - AutoDock4-Zn routing for zinc metalloproteins",
    "  - ~18 seconds per molecule (most expensive stage)"
], 1, 1.5, 11.333, 5.5, font_size=16)

# SLIDE 15
s15 = new_slide("Synthesis Gate & Discovery Ledger")
add_text_box(s15, [
    "• S-8: Synthetic Accessibility",
    "  - Forward Virtual Synthesis: 3-step SMARTS reaction templates",
    "  - Fallback: SAscore ≤ 4.0 heuristic",
    "• Discovery Ledger (SQLite, WAL mode):",
    "  - UUID, SMILES, seed origin, target ID",
    "  - All stage scores and pass/fail status",
    "  - Synthesis status, active learning labels",
    "• Divergence Gate: flags |pKd − (−ΔG/1.3633)| > 2.0",
    "  - Anomalies → quarantined for active learning"
], 1, 1.5, 11, 5.5, font_size=18)

# SLIDE 16
s16 = new_slide("Pre-Docking Funnel: 2,000 Candidates")
data16 = [
    ["Stage", "Survivors", "Cumulative %"],
    ["Initial Pool", "2,000", "100.0%"],
    ["S-1 (PAINS)", "1,980", "99.0%"],
    ["S-2 (QED)", "833", "41.7%"],
    ["S-3/S-4 (Safety)", "359", "18.0%"],
    ["S-4.5 (Solubility)", "358", "17.9%"],
    ["S-5 (3D Conformer)", "318", "15.9%"],
    ["S-6 (StableEGNN)", "27", "1.35%"]
]
add_table_data(s16, data16, 2, 1.5, 9, 4)
add_text_box(s16, ["Highlight: 98.65% eliminated before any docking call\nAll on Intel i5 + MX250 (2GB VRAM) laptop"], 1, 5.8, 11, 1.5, font_size=16)

# SLIDE 17
s17 = new_slide("Active Learning: Self-Improving Model")
add_text_box(s17, [
    "• Perturbation-based Bayesian UCB:",
    "  α(x) = μ_MC(x) + β·σ_MC(x)",
    "  10 MC forward passes, 0.05 Å coordinate jitter, β=1.0",
    "• High uncertainty → model unsure → select for labeling"
], 1, 1.5, 11, 2, font_size=16)
data17 = [
    ["Round", "Train Size", "Test MAE", "Pearson r", "R²"],
    ["0 (Base)", "1,000", "1.5143", "0.2622", "0.0508"],
    ["1 (+100)", "1,100", "1.4853", "0.2846", "0.0783"],
    ["2 (+100)", "1,200", "1.4764", "0.3020", "0.0880"]
]
add_table_data(s17, data17, 1.5, 3.8, 10, 2)
add_text_box(s17, ["Note: MAE −0.038 | R² +73% over 2 rounds"], 1, 6.2, 11, 1, font_size=16)

# SLIDE 18
s18 = new_slide("Ethnobotanical Focus: Ayurvedic Library")
add_text_box(s18, [
    "• 839 curated compounds from 167 plant sources",
    "• 36 botanical families, 48 classical formulations",
    "• Sources: Dr. Duke's Ethnobotanical Database",
    "• Example plants: Zingiber officinale (Ginger), Piper nigrum (Black Pepper)",
    "• COCONUT 2.0: 407,270 natural products for broader screening",
    "• Entourage/Synergy concept:",
    "  - Piperine (Black Pepper): CYP3A4 inhibitor → metabolic shielding",
    "  - Quercetin, Curcumin, EGCG: UGT enzyme inhibitors",
    "• Targets: SARS-CoV-2 3CLpro, AChE (Alzheimer's), HIV-1 Protease"
], 1, 1.5, 11.333, 5.5, font_size=16)

# SLIDE 19
s19 = new_slide("Codebase Architecture")
add_text_box(s19, [
    "Ethnogen_V2/",
    "├── src/ethnogen_nexus/      ← Core pipeline orchestrator",
    "│   ├── run_discovery.py     ← Main entry point",
    "│   ├── core/                ← Filters, conformers, safety",
    "│   ├── models/              ← StableEGNN architecture",
    "│   ├── training/            ← Training & active learning",
    "│   └── database/            ← SQLite ledger",
    "├── scripts/                 ← Batch screening, training",
    "├── targets/                 ← PDB structures (AlphaFold + exp.)",
    "└── data/                    ← PDBbind processed data"
], 1, 1.5, 11, 4.5, font_size=16, is_code=True)
add_text_box(s19, ["Tech: Python 3.11 | PyTorch | PyTorch Geometric | RDKit | AutoDock Vina | SQLite"], 1, 6.5, 11, 1, font_size=16)

# SLIDE 20
s20 = new_slide("Code: Discovery Pipeline Orchestrator")
add_text_box(s20, [
    "for candidate in candidates:",
    "    if not pass_pains_filter(candidate.mol): continue",
    "    if qed_score(candidate.mol) < 0.50: continue",
    "    if herg_risk(candidate.mol) > 0.70: continue",
    "    conf = generate_3d_conformer(candidate.mol, pocket)",
    "    pkd = stable_egnn.predict(conf, pocket_graph)",
    "    if pkd < 5.5: continue",
    "    dg = run_autodock_vina(conf, target_pdb)",
    "    ledger.insert(candidate, pkd, dg, ...)"
], 1, 1.5, 11, 5, font_size=16, is_code=True)

# SLIDE 21
s21 = new_slide("Code: StableEGNN Model")
add_text_box(s21, [
    "# Distance-masked cross-modal interaction",
    "dist = torch.cdist(ligand_coords, pocket_coords)",
    "mask = (dist <= self.cutoff)  # 5.0 Å",
    "",
    "# Equivariant message passing",
    "for layer in self.egnn_layers:",
    "    h, x = layer(h, x, edge_index, edge_attr)",
    "",
    "# Cross-modal aggregation (masked)",
    "cross_msg = masked_aggregate(h_lig, g_prot, mask)",
    "",
    "# Readout → affinity",
    "h_global = global_mean_pool(h, batch)",
    "pkd = self.affinity_head(h_global)  # → scalar pKd"
], 1, 1.2, 11, 5.5, font_size=14, is_code=True)
add_text_box(s21, ["Note: 119,809 params | 3 layers | 64-dim hidden | 25 epochs"], 1, 6.8, 11, 0.5, font_size=14)

# SLIDE 22
s22 = new_slide("Live Demo: Pipeline Execution")
add_text_box(s22, [
    "• Running screening pipeline on candidate batch",
    "• Stage-by-stage pass/fail output",
    "• StableEGNN predictions (pKd values)",
    "• AutoDock Vina docking (ΔG values)",
    "• Ledger entries being committed",
    "",
    "[LIVE DEMO] or [Screenshots from production runs]"
], 1, 1.5, 11, 5.5, font_size=18)

# SLIDE 23
s23 = new_slide("Querying the Discovery Ledger")
add_text_box(s23, [
    "SELECT smiles, predicted_pkd, vina_dg,",
    "       qed, synthesis_status, seed_origin",
    "FROM discovery_ledger",
    "WHERE vina_dg <= -6.5",
    "ORDER BY predicted_pkd DESC;"
], 1, 1.5, 11, 2.5, font_size=16, is_code=True)
add_text_box(s23, [
    "• Thread-safe SQLite (WAL mode)",
    "• Full provenance tracking",
    "• Anomaly flagging for active learning",
    "• Feeds back into model improvement loop"
], 1, 4.5, 11, 2.5, font_size=18)

# SLIDE 24
s24 = new_slide("Key Takeaways")
add_text_box(s24, [
    "1. 3D GNNs suffer from representation collapse → Stable EGNN fixes it with distance masking",
    "2. Honest evaluation (double-disjoint splits) reveals true challenge of affinity prediction",
    "3. EthnoGen makes drug discovery accessible on commodity hardware (98.65% docking reduction)",
    "4. Active learning enables continuous model improvement",
    "5. Traditional medicine + modern AI = promising avenue for drug discovery"
], 1, 1.5, 11.333, 5.5, font_size=20)

# SLIDE 25
s25 = new_slide("Limitations & Future Work")
add_text_box(s25, [
    "• Docking reruns needed with strict hard-fail (no fallback scores)",
    "• Target identity verification (5I6X metadata discrepancy identified & disclosed)",
    "• Wet-lab experimental validation of computational leads",
    "• Random acquisition baselines for active learning comparison",
    "• Expanding beyond Ayurvedic libraries (TCM, African traditional medicine)",
    "• Contact Random Forest outperforms on double-disjoint — improving GNN generalization is open"
], 1, 1.5, 11.333, 5.5, font_size=18)

# SLIDE 26
s26 = new_slide("Publications & Submissions")
add_text_box(s26, [
    "• Stable EGNN → IJCNN 2027 (submitted, double-blind)",
    "• EthnoGen → [Target venue]",
    "• Evidence packages: frozen splits, SHA256 manifests, reproducibility artifacts",
    "• Full evidence CSVs, claim ledgers, and automated integrity tests",
    "• Generative AI disclosure: LLMs used strictly for drafting assistance (IEEE compliant)"
], 1, 1.5, 11.333, 5.5, font_size=18)

# SLIDE 27
s27 = prs.slides.add_slide(blank_layout)
apply_bg(s27)
add_title(s27, "Thank You")
tb = s27.shapes.add_textbox(Inches(1), Inches(3.5), Inches(11.333), Inches(1.5))
p = tb.text_frame.paragraphs[0]
p.text = "Questions?"
p.font.name = 'Calibri'
p.font.size = Pt(28)
p.font.color.rgb = TEXT_COLOR
p.alignment = PP_ALIGN.CENTER
tb2 = s27.shapes.add_textbox(Inches(1), Inches(6), Inches(11.333), Inches(1))
p2 = tb2.text_frame.paragraphs[0]
p2.text = "Arshdeep Singh | arshdeep@... | October 2026"
p2.font.name = 'Calibri'
p2.font.size = Pt(18)
p2.font.color.rgb = SEC_TEXT_COLOR
p2.alignment = PP_ALIGN.CENTER

prs.save(r"D:\Ethnogen_V2\EthnoGen_Full_PPT.pptx")
print("Presentation generated successfully!")
