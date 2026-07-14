---
title: "EthnoGen GNN Model Validation Plan"
status: "Canonical"
version: "2.0"
phase: "Rebuild_v2"
date_created: "2026-07-12"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: "V1 Validation Plan"
superseded_by: null
depends_on: "docs/srs/EthnoGen_Nexus_SRS_v2_1.md"
tags: ["validation", "plan", "splits"]
---

# 🌿 EthnoGen Nexus v2.1: Comprehensive Validation Plan

This validation plan transforms EthnoGen Nexus from a functional engineering project into a rigorously tested computational drug discovery pipeline. It focuses on proving that the **Cascading Funnel** architecture is functionally correct, biologically valid, resource-efficient, and computationally necessary.

**Scope Principle:** This suite exists solely to validate EthnoGen, not to build a generic benchmarking framework. Every experiment must answer one of these core questions:
1. Does the funnel save computation?
2. Does the EGNN make useful predictions?
3. Does the full architecture outperform simpler alternatives?
4. Does it produce biologically plausible and synthesizable candidates?
5. Are the results reproducible and statistically supported?

---

## 🚀 Execution Strategy & Order
To minimize wasted effort in case of pipeline changes, implement the phases in this specific order:
1. **Phase 2 (Model Validation):** Verify the EGNN first.
2. **Phase 3 (Pipeline Validation):** Show the architectural benefit.
3. **Phase 1 (Engineering):** Collect runtime/resource data once the pipeline is stable.
4. **Phase 4 (Biological Validation):** Benchmark against known ligands and external datasets.
5. **Phase 5 (Reproducibility/Statistics):** Run after experiments are finalized.

---

## ⚙️ Phase 1: Engineering Validation
*Goal: Prove the pipeline is fast, scalable, and resource-conscious.*

### 1.1 Funnel Correctness & Latency
*   **Attrition Tracking:** Measure exact Pass/Reject % for all gates (PAINS, QED, hERG, CYP, Serotonin, ESOL, Conformer, EGNN, Vina, Retrosynthesis).
*   **Latency Profiling:** Log average execution time (in milliseconds) per molecule for each stage (S-1 through S-8).

### 1.2 Resource Usage & Scalability Analysis
*   **Hardware Profiling:** Use `psutil` and `pynvml` to track average and peak CPU, RAM, GPU, and VRAM utilization.
*   **Scalability Curve:** Run sets of 100, 500, 1,000, 5,000, and 10,000 molecules. Plot runtime and memory usage to determine if scaling is linear or quadratic.

*(Note: Basic fault tolerance for API/Vina crashes will be implemented for engineering stability, but is not a focus for publication.)*

---

## 🧠 Phase 2: Model Validation (EGNN)
*Goal: Prove that S-6 (AI Judge) accurately predicts affinity, outperforms baselines, and its errors are understood.*

### 2.1 Baselines & Extended Metrics
Compare the EGNN against baselines (Random predictor, Mean predictor, Morgan MLP, GraphConv, MPNN).
*   **Metrics:** MAE, RMSE, Pearson, Spearman Rank Correlation, $R^2$.

### 2.2 Calibration & Uncertainty Estimation
*   **Uncertainty Estimation:** Implement MC Dropout or Deep Ensembles to output predictions with confidence intervals (e.g., Predicted $pK_d = 6.8 \pm 0.3$).
*   **Calibration Plot:** Plot Predicted vs. True scores to visualize systematic bias.

### 2.3 Error & Sensitivity Analysis
*   **Error Analysis:** Plot EGNN prediction error versus molecular properties (Molecular Weight, Rotatable Bonds, TPSA, Novelty) to discover the model's structural blind spots.
*   **Architectural Sensitivity Analysis:** Vary strictly the core architectural hyperparameters: QED ($0.50 \rightarrow 0.45$), SA Score ($4.0 \rightarrow 5.0$), and Novelty threshold. Does pipeline performance collapse, or remain stable?

### 2.4 Ablations
Measure lead quality and computational cost when bypassing critical components:
*   No CPU Safety (Skip S-1 to S-4)
*   No EGNN (Skip S-6)

---

## 🔄 Phase 3: Pipeline Validation
*Goal: Prove the entire architecture makes intelligent decisions and outperforms traditional setups.*

### 3.1 End-to-End Pipeline Benchmark
Compare EthnoGen against realistic structural baselines:
*   **Pipeline A:** Generate $\rightarrow$ Dock Everything $\rightarrow$ Choose top score.
*   **Pipeline B:** Generate $\rightarrow$ Dock $\rightarrow$ ADMET afterwards.
*   **Pipeline C (EthnoGen):** Generate $\rightarrow$ CPU Funnel $\rightarrow$ EGNN $\rightarrow$ Docking $\rightarrow$ Retrosynthesis.
*   **Metrics:** Average docking score, Novelty, QED, runtime, GPU hours, and Final accepted leads.

### 3.2 Decision Quality & Architecture Efficiency
*   **Decision Quality:** Track True Positives, False Positives, False Negatives, Precision, and Recall for each CPU gate. Prove the CPU filters enrich lead quality by comparing the average downstream docking score *before* vs. *after* filtering.
*   **Architecture Efficiency Score:** Calculate exactly how many GPU dockings were avoided vs. lead quality retained compared to the "dock everything" approach.

### 3.3 Active Learning Contribution & Plateau
*   **Isolated Contribution:** Compare prediction error *WITHOUT* Active Learning vs. *WITH* Active Learning to prove the loop drives improvement.
*   **Convergence Plateau:** Plot prediction error against the *number of anomalies resolved* (e.g., 100, 200, 500, 1000). Show that performance eventually plateaus, proving loop convergence.

---

## 🧬 Phase 4: Biological Validation
*Goal: Prove the pipeline generalizes across target classes and identifies valid experimental ligands.*

### 4.1 Independent External Dataset Benchmark (Crucial)
Evaluate the EGNN on a recognized external benchmark (e.g., a subset of **PDBbind** or **BindingDB**).
*   This proves the model functions successfully outside of internally generated data and evaluates true real-world affinity prediction.

### 4.2 Ground-Truth Biological Diversity
Test against known, experimentally validated ligands spanning diverse classes: **viral proteases, kinases, GPCRs, nuclear receptors, and metalloproteins.**
*   *Claim Limit:* This will demonstrate generalization to unseen protein targets within the benchmark (avoiding overreaching claims about "learning physical laws").

### 4.3 Docking Validation
Compare both EGNN predictions AND Vina scores against true *experimental affinity*. 
*   Show whether the EGNN correlates better with experimental reality or Vina, proving the EGNN isn't merely memorizing Vina's scoring biases.

### 4.4 Generative Quality & Retrosynthesis
*   **Novelty & Uniqueness:** Measure Tanimoto similarity against seeds/DrugBank, and track **Uniqueness** (count of unique generated molecules vs duplicates).
*   **Retrosynthesis Bottlenecks:** Log explicit failure reasons in S-8 (e.g., template missing, steric clash, valence failure, timeout) to isolate actual synthesis bottlenecks.

---

## 📊 Phase 5: Reproducibility & Statistics
*Goal: Prove the results are statistically significant and stable.*

### 5.1 Reproducibility & Multi-Run Variance
*   Run the same benchmark 10 separate times. Measure Variance, Runtime, Lead Overlap, and Score Stability.

### 5.2 Statistical Significance
*   Use **paired t-tests**, **Wilcoxon signed-rank tests** (for non-normally distributed metrics), and **bootstrap confidence intervals**. Provide *p*-values and 95% CIs for all major metric improvements.

### 5.3 Task-Specific Model Comparisons
*   Compare against published models *strictly on overlapping tasks* (e.g., compare EGNN affinity prediction against GraphDTA, or generative metrics against Pocket2Mol), avoiding "apples-to-oranges" full pipeline comparisons.

---

## 📎 Appendix: Visualization & Interpretability
*   **A Molecule's Journey:** Trace a single, successful *de novo* candidate step-by-step through the pipeline (Passed PAINS $\rightarrow$ Failed hERG $\rightarrow$ ... $\rightarrow$ Docked $\rightarrow$ Accepted) to provide visual pipeline explainability.
