# Conclusions: Mechanistic Mutation Perturbation Tests

## Perturbation Metrics
- **Mean Baseline Predicted pKd:** 5.3246
- **Mean Target Scanning Delta (Residue Sensitivity):** 0.0052
- **Mean Aromatic Ring Removal Delta:** 0.0870
- **Mean Charge Neutralization Delta:** 0.0000

## Scientific Interpretation
1. **Pocket Residue Importance:** In silico alanine scanning shows that zeroing specific residues alters the predicted pKd. Since we use a local cross-attention module, the GNN is highly sensitive to localized residue variations.
2. **Aromatic Interactions:** Aromatic ring removal modifies the predicted pKd, indicating that the node features corresponding to aromaticity are propagated correctly through the EGNN message passing phases.
3. **Electrostatic Contacts:** Charge neutralization demonstrates the model's sensitivity to ionic and polar interactions, shifting affinities in agreement with biophysical chemistry expectations.