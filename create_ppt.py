import collections
import collections.abc
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Theme Colors
BG_COLOR = RGBColor(0x1B, 0x28, 0x38)
TEXT_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEXT_GRAY = RGBColor(0xCC, 0xCC, 0xCC)
ACCENT_CYAN = RGBColor(0x00, 0xB4, 0xD8)
ACCENT_ORANGE = RGBColor(0xFF, 0x6B, 0x35)
CODE_BG = RGBColor(0x11, 0x1A, 0x24)

# Initialize presentation
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Helper functions
def add_blank_slide():
    slide = prs.slides.add_slide(prs.slide_layouts[6]) # Blank layout
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_COLOR
    bg.line.fill.background()
    return slide

def add_title(slide, text, top=Inches(0.5)):
    txBox = slide.shapes.add_textbox(Inches(0.5), top, Inches(12.333), Inches(1))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = 'Calibri Light'
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = TEXT_WHITE
    return txBox

def add_bullets(slide, items, left=Inches(0.5), top=Inches(1.5), width=Inches(12.333), height=Inches(4), font_size=16, bullet_char="•"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"{bullet_char} {item}"
        p.font.name = 'Calibri'
        p.font.size = Pt(font_size)
        p.font.color.rgb = TEXT_GRAY
        p.level = 0
    return txBox

def add_highlight_box(slide, lines, left=Inches(0.5), top=Inches(5.5), width=Inches(12.333), height=Inches(1.2), color=ACCENT_CYAN):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = BG_COLOR
    shape.line.color.rgb = color
    shape.line.width = Pt(2)
    
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.name = 'Calibri'
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = color
        p.alignment = PP_ALIGN.CENTER
    return shape

def add_code_block(slide, code_text, left=Inches(0.5), top=Inches(1.5), width=Inches(12.333), height=Inches(4.5)):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = CODE_BG
    shape.line.color.rgb = ACCENT_CYAN
    
    tf = shape.text_frame
    tf.word_wrap = True
    
    for i, line in enumerate(code_text.split('\n')):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.name = 'Consolas'
        p.font.size = Pt(11)
        p.font.color.rgb = TEXT_GRAY
    return shape

def add_table(slide, rows, cols, left, top, width, height, col_widths=None):
    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = shape.table
    
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = w
            
    return table

def format_cell(cell, text, bold=False, font_size=14, color=TEXT_WHITE):
    cell.fill.solid()
    cell.fill.fore_color.rgb = BG_COLOR
    p = cell.text_frame.paragraphs[0]
    p.text = text
    p.font.name = 'Calibri'
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color

# --- SLIDE 1: TITLE ---
s1 = add_blank_slide()
txBox = s1.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11.333), Inches(1))
tf = txBox.text_frame
p = tf.paragraphs[0]
p.text = "EthnoGen + Stable EGNN"
p.font.name = 'Calibri Light'
p.font.size = Pt(48)
p.font.bold = True
p.font.color.rgb = TEXT_WHITE
p.alignment = PP_ALIGN.CENTER

txBox = s1.shapes.add_textbox(Inches(1), Inches(3.5), Inches(11.333), Inches(1))
p = txBox.text_frame.paragraphs[0]
p.text = "Computational Drug Discovery from Natural Product Libraries using 3D Geometric Deep Learning"
p.font.name = 'Calibri'
p.font.size = Pt(24)
p.font.color.rgb = ACCENT_CYAN
p.alignment = PP_ALIGN.CENTER
txBox.text_frame.word_wrap = True

txBox = s1.shapes.add_textbox(Inches(1), Inches(6.0), Inches(11.333), Inches(1))
p = txBox.text_frame.paragraphs[0]
p.text = "Arshdeep Singh | Major Project | October 2026"
p.font.name = 'Calibri'
p.font.size = Pt(16)
p.font.color.rgb = TEXT_GRAY
p.alignment = PP_ALIGN.CENTER

# --- SLIDE 2: CONCEPT 1 ---
s2 = add_blank_slide()
add_title(s2, "The Problem: Representation Collapse")
add_bullets(s2, [
    "Protein-ligand binding prediction uses 3D Graph Neural Networks",
    "Ligand: ~20-50 atoms vs Protein pocket: hundreds of atoms",
    "Dense cross-attention acts as global averaging operator",
    "All embeddings become nearly identical → model ignores chemistry"
])
add_highlight_box(s2, [
    "Effective rank: 8.78 → 3.62",
    "Cosine similarity: 0.9975 (nearly identical embeddings)"
], color=ACCENT_ORANGE)

# --- SLIDE 3: CONCEPT 2 ---
s3 = add_blank_slide()
add_title(s3, "The Solution: Distance Masking")
add_bullets(s3, [
    "Real molecular interactions are LOCAL (H-bonds, van der Waals ≤ 5 Å)",
    "Binary mask: M_ij = 1 if ||x_i - x_j|| ≤ 5.0 Å, else 0",
    "Only nearby atoms communicate — preserves local chemical environment",
    "Restores embedding diversity (rank back to 8.78, cosine sim → 0.9545)"
], height=Inches(2.5))

tx = s3.shapes.add_textbox(Inches(0.5), Inches(4.0), Inches(12.333), Inches(0.5))
p = tx.text_frame.paragraphs[0]
p.text = "Architecture:"
p.font.name = 'Calibri'
p.font.size = Pt(18)
p.font.bold = True
p.font.color.rgb = TEXT_WHITE

add_bullets(s3, [
    "3 SE(3)-equivariant layers, dual branch (ligand + protein)",
    "Only 119,809 trainable parameters (extremely lightweight)",
    "SE(3) invariant: output changes by ~10⁻⁶ under rotation/translation"
], top=Inches(4.5), height=Inches(2))

# --- SLIDE 4: CONCEPT 3 ---
s4 = add_blank_slide()
add_title(s4, "Honest Evaluation: Double-Disjoint Splits")
add_bullets(s4, [
    "Standard random splits LEAK information → inflated metrics",
    "Our approach: neither protein family NOR molecule scaffold can appear in both train & test",
    "PDBbind v2020: 5,316 → 4,641 usable complexes",
    "1,510 protein groups × 2,016 scaffolds → 388 bipartite components",
    "Split: 3,712 train / 464 val / 465 test — ZERO overlap"
])
add_highlight_box(s4, [
    "Pearson r drops: 0.57 (random) → 0.39 (double-disjoint)",
    "This is why honest evaluation matters"
])

# --- SLIDE 5: CONCEPT 4 ---
s5 = add_blank_slide()
add_title(s5, "Core Principle: Cheap Filters First")
add_bullets(s5, [
    "CPU filters (milliseconds each) eliminate ~85% of candidates",
    "GPU inference (StableEGNN, ~2.8ms) eliminates another ~13%",
    "Only ~1.35% reach expensive docking (AutoDock Vina, ~18s each)",
    "Active learning: model self-improves by selecting uncertain examples"
])
add_highlight_box(s5, [
    "98.65% of docking calls eliminated",
    "All on: Intel i5 + NVIDIA MX250 (2GB VRAM)"
])

# --- SLIDE 6: FLOW 1 ---
s6 = add_blank_slide()
add_title(s6, "EthnoGen: 8-Stage Screening Pipeline")
t6_data = [
    ["Stage", "Function", "Method", "Resource", "Time"],
    ["S-0", "Candidate Generation", "PhytoFormer / Seed Library", "CPU", "-"],
    ["S-1", "PAINS Filter", "RDKit FilterCatalog", "CPU", "<1ms"],
    ["S-2", "Drug-Likeness", "QED ≥ 0.50", "CPU", "<1ms"],
    ["S-3", "Cardiotoxicity", "hERG / CYP450 classifiers", "CPU", "<1ms"],
    ["S-4", "Neuro Safety", "5-HT2B cross-reactivity", "CPU", "<1ms"],
    ["S-4.5", "Solubility", "Delaney ESOL (LogS ≥ -5)", "CPU", "<1ms"],
    ["S-5", "3D Conformation", "ETKDGv3 + pocket clash", "CPU", "~45ms"],
    ["S-6", "Affinity Screen", "StableEGNN (pKd ≥ 5.5)", "GPU", "~2.8ms"],
    ["S-7", "Physical Docking", "AutoDock Vina", "CPU", "~18s"],
    ["S-8", "Synthesis Check", "FVS / SAscore ≤ 4.0", "CPU", "<1ms"]
]
t6 = add_table(s6, 11, 5, Inches(0.5), Inches(1.5), Inches(12.333), Inches(5))
for r, row_data in enumerate(t6_data):
    for c, cell_text in enumerate(row_data):
        is_header = r == 0
        format_cell(t6.cell(r, c), cell_text, bold=is_header, color=ACCENT_CYAN if is_header else TEXT_GRAY)

# --- SLIDE 7: FLOW 2 ---
s7 = add_blank_slide()
add_title(s7, "Data Flow: One Molecule's Journey")
add_bullets(s7, [
    "1. SMILES string enters pipeline",
    "2. PAINS check → QED score → Safety classifiers (hERG, CYP, 5-HT)",
    "3. Solubility estimated (ESOL)",
    "4. If all pass → 3D coordinates generated in protein pocket (ETKDGv3)",
    "5. Molecular graph + protein pocket → StableEGNN → pKd prediction",
    "6. If pKd ≥ 5.5 → AutoDock Vina for physics-based confirmation",
    "7. If ΔG ≤ -6.5 kcal/mol → synthesis feasibility check",
    "8. Final result logged to SQLite ledger with full provenance"
], bullet_char="")

# --- SLIDE 8: FLOW 3 ---
s8 = add_blank_slide()
add_title(s8, "Funnel Results: 2,000-Candidate Pilot")
t8_data = [
    ["Stage", "Survivors", "Eliminated"],
    ["Initial Pool", "2,000", "-"],
    ["S-1 (PAINS)", "1,980", "20"],
    ["S-2 (QED)", "833", "1,147"],
    ["S-3/S-4 (Safety)", "359", "474"],
    ["S-4.5 (Solubility)", "358", "1"],
    ["S-5 (3D Conformer)", "318", "40"],
    ["S-6 (StableEGNN)", "27", "291"]
]
t8 = add_table(s8, 8, 3, Inches(0.5), Inches(1.5), Inches(8), Inches(3.5))
for r, row_data in enumerate(t8_data):
    for c, cell_text in enumerate(row_data):
        is_header = r == 0
        format_cell(t8.cell(r, c), cell_text, bold=is_header, color=ACCENT_CYAN if is_header else TEXT_GRAY)

add_highlight_box(s8, [
    "98.65% eliminated before docking",
    "Hardware: Intel i5 + MX250 (2GB VRAM) laptop"
], top=Inches(5.5))

# --- SLIDE 9: FLOW 4 ---
s9 = add_blank_slide()
add_title(s9, "Self-Improving Model: Active Learning")
add_bullets(s9, [
    "Run 10 forward passes with tiny coordinate jitter (0.05 Å)",
    "High variance = model is uncertain about this molecule",
    "Select uncertain examples → get labels → retrain model",
    "Perturbation-UCB acquisition: α(x) = μ_MC(x) + β·σ_MC(x)"
], height=Inches(2.5))

t9_data = [
    ["Round", "Training Size", "Test MAE", "Pearson r", "R²"],
    ["0 (Base)", "1,000", "1.5143", "0.2622", "0.0508"],
    ["1 (+100)", "1,100", "1.4853", "0.2846", "0.0783"],
    ["2 (+100)", "1,200", "1.4764", "0.3020", "0.0880"]
]
t9 = add_table(s9, 4, 5, Inches(0.5), Inches(4.5), Inches(12.333), Inches(1.5))
for r, row_data in enumerate(t9_data):
    for c, cell_text in enumerate(row_data):
        is_header = r == 0
        format_cell(t9.cell(r, c), cell_text, bold=is_header, color=ACCENT_CYAN if is_header else TEXT_GRAY)

tx = s9.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(12.333), Inches(0.5))
p = tx.text_frame.paragraphs[0]
p.text = "Note: MAE improved by 0.038 pKd units; R² improved by 73%"
p.font.name = 'Calibri'
p.font.size = Pt(14)
p.font.italic = True
p.font.color.rgb = ACCENT_ORANGE

# --- SLIDE 10: CODE 1 ---
s10 = add_blank_slide()
add_title(s10, "Codebase Architecture")
code10 = """Ethnogen_V2/
├── src/ethnogen_nexus/      ← Core pipeline
│   ├── run_discovery.py     ← Main orchestrator  
│   ├── core/                ← Filters, conformers
│   ├── models/              ← StableEGNN architecture
│   ├── training/            ← Training & active learning
│   └── database/            ← SQLite ledger
├── scripts/                 ← Batch screening, training
├── targets/                 ← PDB structures
└── data/                    ← PDBbind processed data"""
add_code_block(s10, code10, height=Inches(3.5))

tx = s10.shapes.add_textbox(Inches(0.5), Inches(5.5), Inches(12.333), Inches(1))
p = tx.text_frame.paragraphs[0]
p.text = "Python 3.11 | PyTorch | PyTorch Geometric | RDKit | AutoDock Vina | SQLite"
p.font.name = 'Consolas'
p.font.size = Pt(18)
p.font.color.rgb = ACCENT_CYAN
p.alignment = PP_ALIGN.CENTER

# --- SLIDE 11: CODE 2 ---
s11 = add_blank_slide()
add_title(s11, "Code: StableEGNN Distance-Masked Affinity")
code11 = """# Distance-masked cross-modal interaction
dist = torch.cdist(ligand_coords, pocket_coords)  # [N_lig, N_prot]
mask = (dist <= self.cutoff)  # Binary mask: 5.0 Å

# Equivariant message passing (3 layers)
for layer in self.egnn_layers:
    h, x = layer(h, x, edge_index, edge_attr)

# Cross-modal aggregation (only within mask)
cross_msg = masked_aggregate(h_ligand, g_pocket, mask)

# Readout: global mean pool → affinity head
h_global = global_mean_pool(h, batch)
pkd = self.affinity_head(h_global)  # [batch] → scalar pKd"""
add_code_block(s11, code11)

tx = s11.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(12.333), Inches(0.5))
p = tx.text_frame.paragraphs[0]
p.text = "119,809 parameters | 3 equivariant layers | 64-dim hidden"
p.font.name = 'Calibri'
p.font.size = Pt(14)
p.font.italic = True
p.font.color.rgb = ACCENT_CYAN

# --- SLIDE 12: CODE 3 ---
s12 = add_blank_slide()
add_title(s12, "Code: Discovery Pipeline Orchestrator")
code12 = """# Stage-by-stage gating cascade
for candidate in candidates:
    # S-1: PAINS filter
    if not pass_pains_filter(candidate.mol): continue
    # S-2: Drug-likeness  
    if qed_score(candidate.mol) < 0.50: continue
    # S-3/S-4: Safety gates
    if herg_risk(candidate.mol) > 0.70: continue
    # S-5: Generate 3D conformer in pocket
    conf = generate_3d_conformer(candidate.mol, pocket)
    # S-6: StableEGNN affinity prediction
    pkd = stable_egnn.predict(conf, pocket_graph)
    if pkd < 5.5: continue
    # S-7: Physical docking confirmation
    dg = run_autodock_vina(conf, target_pdb)
    # Commit to discovery ledger
    ledger.insert(candidate, pkd, dg, ...)"""
add_code_block(s12, code12)

# --- SLIDE 13: CODE EXECUTION 1 ---
s13 = add_blank_slide()
add_title(s13, "Live Execution: Pipeline in Action")
add_bullets(s13, [
    "Batch processing candidates through S-1 → S-6",
    "StableEGNN inference producing pKd predictions",
    "AutoDock Vina docking confirmation",
    "Results written to SQLite discovery ledger"
], height=Inches(3))

tx = s13.shapes.add_textbox(Inches(0.5), Inches(5.0), Inches(12.333), Inches(1))
p = tx.text_frame.paragraphs[0]
p.text = "[LIVE DEMO — run pipeline on sample batch]"
p.font.name = 'Calibri'
p.font.size = Pt(24)
p.font.bold = True
p.font.color.rgb = ACCENT_CYAN
p.alignment = PP_ALIGN.CENTER

# --- SLIDE 14: CODE EXECUTION 2 ---
s14 = add_blank_slide()
add_title(s14, "Discovery Ledger: Persistent Results")
code14 = """SELECT smiles, predicted_pkd, vina_dg, 
       qed, synthesis_status, seed_origin
FROM discovery_ledger
WHERE vina_dg <= -6.5
ORDER BY predicted_pkd DESC;"""
add_code_block(s14, code14, height=Inches(2.5))

add_bullets(s14, [
    "Thread-safe SQLite in WAL mode",
    "Full provenance: UUID, SMILES, target, all stage scores",
    "Anomaly detection: flags |pKd − (−ΔG/1.3633)| > 2.0",
    "Feeds back into active learning loop"
], top=Inches(4.5))

# --- SLIDE 15: SUMMARY ---
s15 = add_blank_slide()
add_title(s15, "Summary")

# Concepts
tx = s15.shapes.add_textbox(Inches(1), Inches(1.5), Inches(11.333), Inches(1.5))
tf = tx.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "📐 CONCEPTS"
p.font.name = 'Calibri Light'
p.font.size = Pt(24)
p.font.color.rgb = ACCENT_CYAN
p.alignment = PP_ALIGN.CENTER
p2 = tf.add_paragraph()
p2.text = "Distance masking prevents representation collapse;\nhonest evaluation via double-disjoint splits"
p2.font.name = 'Calibri'
p2.font.size = Pt(20)
p2.font.color.rgb = TEXT_WHITE
p2.alignment = PP_ALIGN.CENTER

# Flow
tx2 = s15.shapes.add_textbox(Inches(1), Inches(3.0), Inches(11.333), Inches(1.5))
tf2 = tx2.text_frame
tf2.word_wrap = True
p3 = tf2.paragraphs[0]
p3.text = "🔄 FLOW"
p3.font.name = 'Calibri Light'
p3.font.size = Pt(24)
p3.font.color.rgb = ACCENT_CYAN
p3.alignment = PP_ALIGN.CENTER
p4 = tf2.add_paragraph()
p4.text = "8-stage funnel eliminates 98.65% of candidates\nbefore expensive docking — all on commodity hardware"
p4.font.name = 'Calibri'
p4.font.size = Pt(20)
p4.font.color.rgb = TEXT_WHITE
p4.alignment = PP_ALIGN.CENTER

# Code
tx3 = s15.shapes.add_textbox(Inches(1), Inches(4.5), Inches(11.333), Inches(1.5))
tf3 = tx3.text_frame
tf3.word_wrap = True
p5 = tf3.paragraphs[0]
p5.text = "💻 CODE"
p5.font.name = 'Calibri Light'
p5.font.size = Pt(24)
p5.font.color.rgb = ACCENT_CYAN
p5.alignment = PP_ALIGN.CENTER
p6 = tf3.add_paragraph()
p6.text = "End-to-end pipeline with persistent ledger,\nactive learning, running on i5 + MX250"
p6.font.name = 'Calibri'
p6.font.size = Pt(20)
p6.font.color.rgb = TEXT_WHITE
p6.alignment = PP_ALIGN.CENTER

# Footer
tx_footer = s15.shapes.add_textbox(Inches(1), Inches(6.5), Inches(11.333), Inches(1))
p7 = tx_footer.text_frame.paragraphs[0]
p7.text = "Thank You — Questions?"
p7.font.name = 'Calibri Light'
p7.font.size = Pt(28)
p7.font.bold = True
p7.font.color.rgb = ACCENT_ORANGE
p7.alignment = PP_ALIGN.CENTER

# Save presentation
prs.save(r"D:\Ethnogen_V2\EthnoGen_Mentor_PPT.pptx")
print("Presentation generated successfully at D:\\Ethnogen_V2\\EthnoGen_Mentor_PPT.pptx")
