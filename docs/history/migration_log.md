---
title: "EthnoGen Documentation Migration Log (Phase 2)"
status: "Canonical"
version: "1.0"
phase: "Hardening"
date_created: "2026-07-13"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: "docs/audits/documentation_audit_report.md"
tags: ["migration", "logs", "reorganization"]
---
# 📂 EthnoGen Documentation Migration Log

This logbook strictly records the original location, target location, and properties of all migrated documents during Phase 2.

| Title | Original Location | New Location | Status | Phase |
| :--- | :--- | :--- | :---: | :---: |
| EthnoGen Nexus System Requirements Specification v2.1 | `.docs/EthnoGen_Nexus_SRS_v2_1.md` | `docs/srs/EthnoGen_Nexus_SRS_v2_1.md` | Canonical | Rebuild_v2 |
| EthnoGen Project Ledger and Database Contracts | `.docs/project_ledger.md` | `docs/srs/project_ledger.md` | Canonical | Rebuild_v2 |
| Duplicate SRS copy (docs/) | `docs/EthnoGen_Nexus_SRS_v2_1.md` | `docs/archive/duplicates/docs_EthnoGen_Nexus_SRS_v2_1.md` | Duplicate | Rebuild_v2 |
| EthnoGen Nexus Project Architecture Map | `.docs/PROJECT_ARCHITECTURE.md` | `docs/architecture/PROJECT_ARCHITECTURE.md` | Canonical | Rebuild_v2 |
| Duplicate Architecture Map (docs/) | `docs/PROJECT_ARCHITECTURE.md` | `docs/archive/duplicates/docs_PROJECT_ARCHITECTURE.md` | Duplicate | Rebuild_v2 |
| Experiment 1 Conclusions: Stable Baseline GNN | `experiments/exp01_stable_baseline/conclusions.md` | `docs/experiments/exp01_conclusions.md` | Canonical | Rebuild_v2 |
| Experiment 2 Conclusions: Scaffold Split Evaluation | `experiments/exp02_scaffold_split/conclusions.md` | `docs/experiments/exp02_conclusions.md` | Canonical | Rebuild_v2 |
| Experiment 3 Conclusions: Protein Target Split Evaluation | `experiments/exp03_protein_split/conclusions.md` | `docs/experiments/exp03_conclusions.md` | Canonical | Rebuild_v2 |
| Experiment 4 Conclusions: Double Held-Out splits | `experiments/exp04_double_holdout/conclusions.md` | `docs/experiments/exp04_conclusions.md` | Canonical | Rebuild_v2 |
| Experiment 5 Conclusions: Gated Cross-Attention Fusion | `experiments/exp05_cross_attention/conclusions.md` | `docs/experiments/exp05_conclusions.md` | Canonical | Rebuild_v2 |
| Experiment 6 Conclusions: Alanine Mutagenesis Scanning | `experiments/exp06_mutagenesis/conclusions.md` | `docs/experiments/exp06_conclusions.md` | Canonical | Rebuild_v2 |
| Experiment 7 Conclusions: Model Interpretability Probing | `experiments/exp07_interpretability/conclusions.md` | `docs/experiments/exp07_conclusions.md` | Canonical | Rebuild_v2 |
| EthnoGen Nexus: Red Team Pipeline Audit | `Latest fix/red_team_pipeline_audit.md` | `docs/audits/red_team_pipeline_audit.md` | Canonical | Hardening |
| EthnoGen Forensic Appendix on Representation Collapse | `forensic_appendix.md` | `docs/audits/forensic_appendix.md` | Historical | Shortcut_Discovery |
| EthnoGen Forensic Inventory Audit | `forensic_inventory_report.md` | `docs/audits/forensic_inventory_report.md` | Historical | Shortcut_Discovery |
| EthnoGen Data Audit and Bias Analysis | `data audit results.md` | `docs/audits/data_audit_results.md` | Historical | Shortcut_Discovery |
| EthnoGen UI Bug Investigation Report | `UI_BUG_REPORT.md` | `docs/audits/UI_BUG_REPORT.md` | Historical | Shortcut_Discovery |
| EthnoGen Repository Documentation Audit & Reorganization Strategy (Phase 1) | `documentation_audit_report.md` | `docs/audits/documentation_audit_report.md` | Canonical | Hardening |
| EthnoGen Codebase Review Notes | `.docs/codebase_review.md` | `docs/audits/codebase_review.md` | Historical | Shortcut_Discovery |
| Intel Unnati Summer Hackathon: Executive Summary Slide | `hackathon/01_Executive_Summary.md` | `docs/hackathon/01_Executive_Summary.md` | Canonical | Hardening |
| Intel Unnati Summer Hackathon: Project Overview Slide | `hackathon/02_Project_Overview.md` | `docs/hackathon/02_Project_Overview.md` | Canonical | Hardening |
| Intel Unnati Summer Hackathon: Technical Report Slide | `hackathon/03_Technical_Report.md` | `docs/hackathon/03_Technical_Report.md` | Canonical | Hardening |
| Intel Unnati Summer Hackathon: Project Brochure Slide | `hackathon/04_Project_Brochure.md` | `docs/hackathon/04_Project_Brochure.md` | Canonical | Hardening |
| Intel Unnati Summer Hackathon: Project Fact Sheet | `hackathon/05_Project_Fact_Sheet.md` | `docs/hackathon/05_Project_Fact_Sheet.md` | Canonical | Hardening |
| Intel Unnati Summer Hackathon: Funding Request Slide | `hackathon/06_Funding_Request.md` | `docs/hackathon/06_Funding_Request.md` | Canonical | Hardening |
| Intel Unnati Summer Hackathon: Technical Achievements | `hackathon/07_Technical_Achievements.md` | `docs/hackathon/07_Technical_Achievements.md` | Canonical | Hardening |
| Intel Unnati Summer Hackathon: Research Contributions | `hackathon/08_Research_Contributions.md` | `docs/hackathon/08_Research_Contributions.md` | Canonical | Hardening |
| Intel Unnati Summer Hackathon: Appendix Slide | `hackathon/09_Appendix.md` | `docs/hackathon/09_Appendix.md` | Canonical | Hardening |
| EthnoGen Validation and Representation Metrics | `validation/validation_report.md` | `docs/validation/validation_report.md` | Canonical | Rebuild_v2 |
| EthnoGen V2 Validation Run Results | `validation/results.md` | `docs/validation/results.md` | Canonical | Rebuild_v2 |
| EthnoGen GNN Model Validation Plan | `.docs/validation_plan.md` | `docs/validation/validation_plan.md` | Canonical | Rebuild_v2 |
| ChatGPT LLM Evaluator Feedback Log | `validation/chatgpt.md` | `docs/validation/chatgpt.md` | Canonical | Rebuild_v2 |
| EthnoGen Deep Audit Validation Results | `validation/deep_audit_results.md` | `docs/validation/deep_audit_results.md` | Canonical | Rebuild_v2 |
| EthnoGen Forensic Audit Validation Report | `validation/forensic_audit_report.md` | `docs/validation/forensic_audit_report.md` | Canonical | Rebuild_v2 |
| EthnoGen Nexus V2 Training Report (PDBbind Splits) | `TRAINING_REPORT.md` | `docs/history/TRAINING_REPORT.md` | Canonical | Rebuild_v2 |
| EthnoGen Nexus Hardening Verification Report (Stage 5 & 8) | `SESSION_2_VERIFICATION_REPORT.md` | `docs/history/SESSION_2_VERIFICATION_REPORT.md` | Canonical | Hardening |
| EthnoGen Nexus V2 Rebuild Chronicle & Event History | `V2_REBUILD_HISTORY.md` | `docs/history/V2_REBUILD_HISTORY.md` | Canonical | Rebuild_v2 |
| EthnoGen Nexus V2 Rebuild Scientific Proofs & Audits Log | `V2_REBUILD_PROOFS.md` | `docs/history/V2_REBUILD_PROOFS.md` | Canonical | Hardening |
| EthnoGen Nexus Persistent Intervention Log | `validation/intervention_log.md` | `docs/history/intervention_log.md` | Canonical | Hardening |
| Staging Cache Copy: Rebuild Logbook | `Latest fix/v2_rebuild_logbook.md` | `docs/archive/duplicates/Latest_fix_v2_rebuild_logbook.md` | Duplicate | Rebuild_v2 |
| Staging Cache Copy: Rebuild Checklist | `Latest fix/v2_rebuild_plan.md` | `docs/archive/duplicates/Latest_fix_v2_rebuild_plan.md` | Duplicate | Rebuild_v2 |
| Staging Cache Copy: Training Report | `Latest fix/TRAINING_REPORT.md` | `docs/archive/duplicates/Latest_fix_TRAINING_REPORT.md` | Duplicate | Rebuild_v2 |
| Staging Cache Copy: Verification Report | `Latest fix/SESSION_2_VERIFICATION_REPORT.md` | `docs/archive/duplicates/Latest_fix_SESSION_2_VERIFICATION_REPORT.md` | Duplicate | Hardening |
| Staging Cache Copy: Legacy Verification Report | `Latest fix/VERIFICATION_REPORT.md` | `docs/archive/duplicates/Latest_fix_VERIFICATION_REPORT.md` | Duplicate | Rebuild_v2 |
| Staging Cache Copy: Intervention Log | `Latest fix/intervention_log.md` | `docs/archive/duplicates/Latest_fix_intervention_log.md` | Duplicate | Hardening |
| Staging Cache Copy: Run Verification Report | `verification_run_20260713/VERIFICATION_REPORT.md` | `docs/archive/duplicates/verification_run_20260713_VERIFICATION_REPORT.md` | Duplicate | Rebuild_v2 |
| Superseded: EthnoGen Executive Report v1.0 | `executive_report.md` | `docs/archive/superseded/executive_report.md` | Superseded | V1_PoC |
| Superseded: EthnoGen Technical Report v1.0 | `technical_report.md` | `docs/archive/superseded/technical_report.md` | Superseded | V1_PoC |
| Superseded: EthnoGen Final Report v1.0 | `final_report.md` | `docs/archive/superseded/final_report.md` | Superseded | V1_PoC |
| Superseded: Pre-fix Validation Results | `pre_fix_validation/results.md` | `docs/archive/superseded/pre_fix_validation_results.md` | Superseded | Shortcut_Discovery |
| Superseded: Pre-fix Validation Collapse Report | `pre_fix_validation/validation_report.md` | `docs/archive/superseded/pre_fix_validation_validation_report.md` | Superseded | Shortcut_Discovery |
| Superseded: Pre-fix ChatGPT Feedback Log | `pre_fix_validation/chatgpt.md` | `docs/archive/superseded/pre_fix_validation_chatgpt.md` | Superseded | Shortcut_Discovery |
| Superseded: Pre-fix Deep Audit Results | `pre_fix_validation/deep_audit_results.md` | `docs/archive/superseded/pre_fix_validation_deep_audit_results.md` | Superseded | Shortcut_Discovery |
| Superseded: Pre-fix Forensic Audit Report | `pre_fix_validation/forensic_audit_report.md` | `docs/archive/superseded/pre_fix_validation_forensic_audit_report.md` | Superseded | Shortcut_Discovery |
| Superseded: Pre-fix Interventions Log | `pre_fix_validation/intervention_log.md` | `docs/archive/superseded/pre_fix_validation_intervention_log.md` | Superseded | Shortcut_Discovery |
| EthnoGen Agent Execution Rules and Directives | `AGENTS.md` | `docs/references/AGENTS.md` | Canonical | Rebuild_v2 |
| EthnoGen V1 Salvage Notes & Split Isolation Keys | `SALVAGE_NOTES.md` | `docs/references/SALVAGE_NOTES.md` | Historical | Shortcut_Discovery |
| EthnoGen Master Project Dossier | `MASTER_PROJECT_DOSSIER.md` | `docs/references/MASTER_PROJECT_DOSSIER.md` | Historical | Shortcut_Discovery |
| Validation Metrics Table: ablation_study.csv | `validation/tables/ablation_study.csv` | `docs/validation/tables/ablation_study.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: biological_validation.csv | `validation/tables/biological_validation.csv` | `docs/validation/tables/biological_validation.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: biological_validation_by_family.csv | `validation/tables/biological_validation_by_family.csv` | `docs/validation/tables/biological_validation_by_family.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: calibration_robustness.csv | `validation/tables/calibration_robustness.csv` | `docs/validation/tables/calibration_robustness.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: comprehensive_threshold_sweep.csv | `validation/tables/comprehensive_threshold_sweep.csv` | `docs/validation/tables/comprehensive_threshold_sweep.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: conformal_uncertainty.csv | `validation/tables/conformal_uncertainty.csv` | `docs/validation/tables/conformal_uncertainty.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: cost_analysis.csv | `validation/tables/cost_analysis.csv` | `docs/validation/tables/cost_analysis.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: database_forensics.csv | `validation/tables/database_forensics.csv` | `docs/validation/tables/database_forensics.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: decision_quality.csv | `validation/tables/decision_quality.csv` | `docs/validation/tables/decision_quality.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: egnn_comprehensive_metrics.csv | `validation/tables/egnn_comprehensive_metrics.csv` | `docs/validation/tables/egnn_comprehensive_metrics.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: egnn_evaluation.csv | `validation/tables/egnn_evaluation.csv` | `docs/validation/tables/egnn_evaluation.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: error_analysis.csv | `validation/tables/error_analysis.csv` | `docs/validation/tables/error_analysis.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: fold_by_fold_metrics.csv | `validation/tables/fold_by_fold_metrics.csv` | `docs/validation/tables/fold_by_fold_metrics.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: forensic_ablation_results.csv | `validation/tables/forensic_ablation_results.csv` | `docs/validation/tables/forensic_ablation_results.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: funnel_attrition.csv | `validation/tables/funnel_attrition.csv` | `docs/validation/tables/funnel_attrition.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: gate_contributions.csv | `validation/tables/gate_contributions.csv` | `docs/validation/tables/gate_contributions.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: per_stage_runtime.csv | `validation/tables/per_stage_runtime.csv` | `docs/validation/tables/per_stage_runtime.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: pipeline_benchmark.csv | `validation/tables/pipeline_benchmark.csv` | `docs/validation/tables/pipeline_benchmark.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: prediction_errors.csv | `validation/tables/prediction_errors.csv` | `docs/validation/tables/prediction_errors.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: reproducibility_summary.csv | `validation/tables/reproducibility_summary.csv` | `docs/validation/tables/reproducibility_summary.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: residual_histogram_bins.csv | `validation/tables/residual_histogram_bins.csv` | `docs/validation/tables/residual_histogram_bins.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: residual_scatter_data.csv | `validation/tables/residual_scatter_data.csv` | `docs/validation/tables/residual_scatter_data.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: robustness_analysis.csv | `validation/tables/robustness_analysis.csv` | `docs/validation/tables/robustness_analysis.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: scalability_metrics.csv | `validation/tables/scalability_metrics.csv` | `docs/validation/tables/scalability_metrics.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: sensitivity_sweep.csv | `validation/tables/sensitivity_sweep.csv` | `docs/validation/tables/sensitivity_sweep.csv` | Canonical | Rebuild_v2 |
| Validation Metrics Table: statistical_significance.csv | `validation/tables/statistical_significance.csv` | `docs/validation/tables/statistical_significance.csv` | Canonical | Rebuild_v2 |
| Biological Benchmark Dataset JSON | `validation/datasets/biological_benchmark.json` | `docs/validation/datasets/biological_benchmark.json` | Canonical | Rebuild_v2 |
| Superseded Validation Table: ablation_study.csv | `pre_fix_validation/tables/ablation_study.csv` | `docs/archive/superseded/pre_fix_validation_tables/ablation_study.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: biological_validation.csv | `pre_fix_validation/tables/biological_validation.csv` | `docs/archive/superseded/pre_fix_validation_tables/biological_validation.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: biological_validation_by_family.csv | `pre_fix_validation/tables/biological_validation_by_family.csv` | `docs/archive/superseded/pre_fix_validation_tables/biological_validation_by_family.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: calibration_robustness.csv | `pre_fix_validation/tables/calibration_robustness.csv` | `docs/archive/superseded/pre_fix_validation_tables/calibration_robustness.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: comprehensive_threshold_sweep.csv | `pre_fix_validation/tables/comprehensive_threshold_sweep.csv` | `docs/archive/superseded/pre_fix_validation_tables/comprehensive_threshold_sweep.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: conformal_uncertainty.csv | `pre_fix_validation/tables/conformal_uncertainty.csv` | `docs/archive/superseded/pre_fix_validation_tables/conformal_uncertainty.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: cost_analysis.csv | `pre_fix_validation/tables/cost_analysis.csv` | `docs/archive/superseded/pre_fix_validation_tables/cost_analysis.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: database_forensics.csv | `pre_fix_validation/tables/database_forensics.csv` | `docs/archive/superseded/pre_fix_validation_tables/database_forensics.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: decision_quality.csv | `pre_fix_validation/tables/decision_quality.csv` | `docs/archive/superseded/pre_fix_validation_tables/decision_quality.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: egnn_comprehensive_metrics.csv | `pre_fix_validation/tables/egnn_comprehensive_metrics.csv` | `docs/archive/superseded/pre_fix_validation_tables/egnn_comprehensive_metrics.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: egnn_evaluation.csv | `pre_fix_validation/tables/egnn_evaluation.csv` | `docs/archive/superseded/pre_fix_validation_tables/egnn_evaluation.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: error_analysis.csv | `pre_fix_validation/tables/error_analysis.csv` | `docs/archive/superseded/pre_fix_validation_tables/error_analysis.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: fold_by_fold_metrics.csv | `pre_fix_validation/tables/fold_by_fold_metrics.csv` | `docs/archive/superseded/pre_fix_validation_tables/fold_by_fold_metrics.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: forensic_ablation_results.csv | `pre_fix_validation/tables/forensic_ablation_results.csv` | `docs/archive/superseded/pre_fix_validation_tables/forensic_ablation_results.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: funnel_attrition.csv | `pre_fix_validation/tables/funnel_attrition.csv` | `docs/archive/superseded/pre_fix_validation_tables/funnel_attrition.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: gate_contributions.csv | `pre_fix_validation/tables/gate_contributions.csv` | `docs/archive/superseded/pre_fix_validation_tables/gate_contributions.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: per_stage_runtime.csv | `pre_fix_validation/tables/per_stage_runtime.csv` | `docs/archive/superseded/pre_fix_validation_tables/per_stage_runtime.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: pipeline_benchmark.csv | `pre_fix_validation/tables/pipeline_benchmark.csv` | `docs/archive/superseded/pre_fix_validation_tables/pipeline_benchmark.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: prediction_errors.csv | `pre_fix_validation/tables/prediction_errors.csv` | `docs/archive/superseded/pre_fix_validation_tables/prediction_errors.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: reproducibility_summary.csv | `pre_fix_validation/tables/reproducibility_summary.csv` | `docs/archive/superseded/pre_fix_validation_tables/reproducibility_summary.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: residual_histogram_bins.csv | `pre_fix_validation/tables/residual_histogram_bins.csv` | `docs/archive/superseded/pre_fix_validation_tables/residual_histogram_bins.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: residual_scatter_data.csv | `pre_fix_validation/tables/residual_scatter_data.csv` | `docs/archive/superseded/pre_fix_validation_tables/residual_scatter_data.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: robustness_analysis.csv | `pre_fix_validation/tables/robustness_analysis.csv` | `docs/archive/superseded/pre_fix_validation_tables/robustness_analysis.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: scalability_metrics.csv | `pre_fix_validation/tables/scalability_metrics.csv` | `docs/archive/superseded/pre_fix_validation_tables/scalability_metrics.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: sensitivity_sweep.csv | `pre_fix_validation/tables/sensitivity_sweep.csv` | `docs/archive/superseded/pre_fix_validation_tables/sensitivity_sweep.csv` | Superseded | Shortcut_Discovery |
| Superseded Validation Table: statistical_significance.csv | `pre_fix_validation/tables/statistical_significance.csv` | `docs/archive/superseded/pre_fix_validation_tables/statistical_significance.csv` | Superseded | Shortcut_Discovery |
| Historical Directory Tree Export Map | `.docs/directory_tree_export.txt` | `docs/references/directory_tree_export.txt` | Historical | Rebuild_v2 |
| Full Pre-Fix Codebase and Documentation Snapshot (July 12, 2026) | `pre_fix_snapshot/` | `docs/archive/snapshots/pre_fix_snapshot/` | Snapshot | Shortcut_Discovery |
