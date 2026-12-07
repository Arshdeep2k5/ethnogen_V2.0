# EVAL/ENVIRONMENT.md
# Exact Runtime Environment Specification for Research Evaluation

**Verification Timestamp:** 2026-09-23T19:54:25+05:30  
**Project Root:** `D:\Ethnogen_V2`  
**Execution Context:** Local Windows Workstation (Active Research Environment)

---

## 1. Hardware Specification
* **Operating System:** Windows 10 Pro (Build 10.0.26200-SP0, 64-bit AMD64)
* **CPU:** 8 Logical Cores
* **System RAM:** 11.83 GB Total
* **GPU Accelerator:** NVIDIA GeForce MX250
* **GPU Memory (VRAM):** 2.0 GB GDDR5
* **CUDA Driver / Runtime:** CUDA 11.8 (Supported via PyTorch `cu118`)
* **Active CUDA Devices:** 1 (`GeForce MX250`)

---

## 2. Python & Scientific Computing Toolchain
* **Python Runtime:** Python 3.11.9 (tags/v3.11.9:de54cf5, Apr 2 2024, MSC v.1938 64 bit)
* **PyTorch:** `2.7.1+cu118` (CUDA Acceleration Active)
* **PyTorch Geometric (PyG):** `2.7.0`
* **RDKit:** `2026.03.1`
* **NumPy:** `1.26.4`
* **pandas:** `2.3.3`
* **SciPy:** `1.17.1`
* **scikit-learn:** `1.8.0`

---

## 3. Git Version Control State
* **Current Branch:** `main`
* **Current HEAD Commit:** `fdd0e5a1a6d6fd4c19d9a09f323ce9d82a6ab4ca`
  - *Commit Message:* `feat(screen): lower thresholds to pKd>=5.0, Vina<=-7.0 to capture true 10uM hits`
  - *Commit Date:* Sat Jul 18 12:00:59 2026 +0530
* **Tracking Remote URL:** `https://github.com/Arshdeep2k5/ethnogen_V2.0.git`
* **Remote Tracking Branch:** `origin/main`
* **Latest `origin/main` Commit:** `54a6d144f35c11017380b4837b2f81f41983d420`
* **Branch Divergence:** Local `main` is **9 commits ahead** of `origin/main` (0 commits behind)
* **Working Tree State:**
  - Modified uncommitted: `run_overnight_production.py`
  - Untracked files: `.chronos/`, `ayur_phytochemical_inventory.json`, `biothon2026_demo_audit.md`

---

## 4. Frozen Canonical Checkpoint Verification
* **File:** `EVAL/checkpoints/stable_egnn_v2.pt` (copied from `models_cache/stable_egnn_v2.pt`)
* **File Size:** 518,185 bytes
* **MD5 Checksum:** `38efafcd64c1f8ff793484caa489143d`
* **SHA-256 Checksum:** `e03ca2b0abec396d04e34f8ba71b8d4d47f78c64518c37a3753064feeaf9182e`
* **Architecture Class:** `StableEGNN` (V2, 3 equivariant layers, `node_dim=9`, `hidden_dim=64`, `protein_dim=320`, `DistanceMaskedAttention` 5.0 Å)
* **Trainable Parameter Count:** 124,294 parameters
* **State Dict Compatibility:** Strict load (`strict=True`) matched 100% of keys (0 missing, 0 unexpected).
