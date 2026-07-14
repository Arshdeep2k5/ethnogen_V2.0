import os
import csv
import json
import torch
import random
import argparse
from torch.utils.data import Dataset, DataLoader
from tqdm import tqdm
from ethnogen_nexus.models.phytoformer import PhytoFormer

# Setup paths
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../data"))
MODELS_CACHE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../models_cache"))
COCONUT_CSV = os.path.join(DATA_DIR, "coconut", "coconut_csv_lite-07-2026.csv")
AYUR_JSON = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../ayur_phytochemical_inventory.json"))
WEIGHTS_PATH = os.path.join(MODELS_CACHE_DIR, "phytoformer.pt")

class SMILESDataset(Dataset):
    def __init__(self, smiles_list, model, max_seq_len=256):
        self.smiles_list = smiles_list
        self.model = model
        self.max_seq_len = max_seq_len

    def __len__(self):
        return len(self.smiles_list)

    def __getitem__(self, idx):
        smiles = self.smiles_list[idx]
        tokens = self.model.tokenize(smiles)
        
        # Truncate if necessary
        if len(tokens) > self.max_seq_len:
            tokens = tokens[:self.max_seq_len-1] + [self.model.token_to_idx["</s>"]]
            
        # Pad sequence
        pad_idx = self.model.token_to_idx["<pad>"]
        padded_tokens = tokens + [pad_idx] * (self.max_seq_len - len(tokens))
        
        # Create input (x) and target (y) shifted by 1
        x = torch.tensor(padded_tokens[:-1], dtype=torch.long)
        y = torch.tensor(padded_tokens[1:], dtype=torch.long)
        
        return x, y

def load_coconut_smiles(limit=None):
    smiles = []
    if not os.path.exists(COCONUT_CSV):
        raise FileNotFoundError(f"COCONUT CSV not found at {COCONUT_CSV}")
    
    with open(COCONUT_CSV, 'r', encoding='utf-8') as f:
        # Sniff delimiter or assume comma
        reader = csv.reader(f)
        header = next(reader)
        try:
            smiles_idx = header.index("canonical_smiles")
        except ValueError:
            # Fallback if not found
            smiles_idx = 2
            
        for row in reader:
            if len(row) > smiles_idx:
                smi = row[smiles_idx].strip()
                if smi:
                    smiles.append(smi)
            if limit and len(smiles) >= limit:
                break
    return smiles

def load_ayur_smiles():
    if not os.path.exists(AYUR_JSON):
        raise FileNotFoundError(f"Ayurvedic JSON not found at {AYUR_JSON}")
        
    with open(AYUR_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    smiles = [item["canonical_smiles"] for item in data if "canonical_smiles" in item]
    return smiles

def train_loop(model, dataloader, optimizer, criterion, device, epochs=1, phase=""):
    model.train()
    for epoch in range(epochs):
        total_loss = 0
        progress = tqdm(dataloader, desc=f"{phase} Epoch {epoch+1}/{epochs}")
        
        for batch_idx, (x, y) in enumerate(progress):
            x, y = x.to(device), y.to(device)
            
            optimizer.zero_grad()
            logits = model(x) # [B, T, V]
            
            # Reshape for CrossEntropyLoss
            B, T, V = logits.shape
            logits_flat = logits.view(B * T, V)
            y_flat = y.view(-1)
            
            loss = criterion(logits_flat, y_flat)
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            if batch_idx % 10 == 0:
                progress.set_postfix({"Loss": f"{loss.item():.4f}"})
                
        avg_loss = total_loss / len(dataloader)
        print(f"[{phase}] Epoch {epoch+1} Average Loss: {avg_loss:.4f}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=10000, help="Limit number of COCONUT samples for speed")
    parser.add_argument("--epochs", type=int, default=1, help="Number of epochs per phase")
    parser.add_argument("--batch_size", type=int, default=32, help="Batch size")
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    if not os.path.exists(MODELS_CACHE_DIR):
        os.makedirs(MODELS_CACHE_DIR, exist_ok=True)

    # Initialize model
    print("Initializing PhytoFormer...")
    model = PhytoFormer().to(device)
    
    # Check if we should resume from existing weights
    if os.path.exists(WEIGHTS_PATH):
        print("Loading existing weights before fine-tuning...")
        model.load_state_dict(torch.load(WEIGHTS_PATH, map_location=device))
        
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-4)
    # Ignore <pad> token index in loss
    pad_idx = model.token_to_idx["<pad>"]
    criterion = torch.nn.CrossEntropyLoss(ignore_index=pad_idx)

    # 1. Pre-training on COCONUT
    print(f"Loading COCONUT dataset (limit={args.limit})...")
    coconut_smiles = load_coconut_smiles(limit=args.limit)
    print(f"Loaded {len(coconut_smiles)} natural product SMILES.")
    
    coconut_dataset = SMILESDataset(coconut_smiles, model)
    coconut_loader = DataLoader(coconut_dataset, batch_size=args.batch_size, shuffle=True)
    
    print("--- Starting PRE-TRAINING (COCONUT) ---")
    train_loop(model, coconut_loader, optimizer, criterion, device, epochs=args.epochs, phase="Pre-train")
    
    # 2. Fine-tuning on Ayurvedic
    print("\nLoading Ayurvedic dataset...")
    ayur_smiles = load_ayur_smiles()
    print(f"Loaded {len(ayur_smiles)} Ayurvedic phytochemical SMILES.")
    
    ayur_dataset = SMILESDataset(ayur_smiles, model)
    ayur_loader = DataLoader(ayur_dataset, batch_size=args.batch_size, shuffle=True)
    
    # Lower learning rate for fine-tuning
    for param_group in optimizer.param_groups:
        param_group['lr'] = 1e-5
        
    print("--- Starting FINE-TUNING (Ayurvedic) ---")
    train_loop(model, ayur_loader, optimizer, criterion, device, epochs=args.epochs, phase="Fine-tune")
    
    # Save Model
    torch.save(model.state_dict(), WEIGHTS_PATH)
    print(f"\nTraining Complete! Weights saved to {WEIGHTS_PATH}")

if __name__ == "__main__":
    main()
