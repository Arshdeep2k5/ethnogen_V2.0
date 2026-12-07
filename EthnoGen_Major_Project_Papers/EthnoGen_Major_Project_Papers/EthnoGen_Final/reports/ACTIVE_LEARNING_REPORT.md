# EthnoGen Active-Learning Report

The feedback experiment uses 2,876 3D protein-ligand complexes, a fixed 300-complex held-out test set, 1,000 initial training examples, and a 1,500-example unlabeled pool. Two rounds acquire 100 examples each using a perturbation-based upper-confidence form with beta=1.0.

Test MAE: 1.5143 (round 0), 1.4853 (round 1), 1.4764 (round 2).
Pearson r: 0.2622, 0.2846, 0.3020.

Interpretation must remain conservative: the paper explicitly notes that no random-acquisition control was included, so the observed trajectory does not isolate the causal contribution of the acquisition policy.
