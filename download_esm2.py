import os
import sys
import torch
import torch.nn as nn
from transformers import EsmModel
from onnxruntime.quantization import quantize_dynamic, QuantType

class EsmModelWrapper(nn.Module):
    def __init__(self):
        super().__init__()
        # Load the base model (which outputs 320-dim hidden states)
        self.model = EsmModel.from_pretrained("facebook/esm2_t6_8M_UR50D")
        
    def forward(self, input_ids, attention_mask):
        outputs = self.model(input_ids=input_ids, attention_mask=attention_mask)
        return outputs.last_hidden_state

def export_and_quantize():
    target_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models_cache")
    os.makedirs(target_dir, exist_ok=True)
    
    full_onnx_path = os.path.join(target_dir, "esm2_t6_8M_UR50D_full.onnx")
    quantized_onnx_path = os.path.join(target_dir, "esm2_t6_8M_UR50D_quantized.onnx")
    
    # 1. Export wrapper model to ONNX
    print("[ESM-2 EXPORT] Downloading PyTorch weights and tracing ESM-2 model...")
    try:
        wrapper = EsmModelWrapper()
        wrapper.eval()
    except Exception as e:
        print(f"[ESM-2 EXPORT] ERROR: Failed to load PyTorch model: {e}")
        return False
        
    print("[ESM-2 EXPORT] Tracing model to ONNX...")
    dummy_input_ids = torch.zeros((1, 10), dtype=torch.long)
    dummy_attention_mask = torch.ones((1, 10), dtype=torch.long)
    
    try:
        torch.onnx.export(
            wrapper,
            (dummy_input_ids, dummy_attention_mask),
            full_onnx_path,
            input_names=["input_ids", "attention_mask"],
            output_names=["last_hidden_state"],
            dynamic_axes={
                "input_ids": {0: "batch_size", 1: "sequence_length"},
                "attention_mask": {0: "batch_size", 1: "sequence_length"},
                "last_hidden_state": {0: "batch_size", 1: "sequence_length"}
            },
            opset_version=14
        )
        print(f"[ESM-2 EXPORT] Base model exported successfully to: {full_onnx_path}")
    except Exception as e:
        print(f"[ESM-2 EXPORT] ERROR: Export failed: {e}")
        if os.path.exists(full_onnx_path):
            os.remove(full_onnx_path)
        return False
        
    # 2. Dynamic Quantization
    print("[ESM-2 EXPORT] Quantizing ONNX model to int8...")
    try:
        quantize_dynamic(
            model_input=full_onnx_path,
            model_output=quantized_onnx_path,
            weight_type=QuantType.QUInt8
        )
        print(f"[ESM-2 EXPORT] Quantization complete! Quantized model saved to: {quantized_onnx_path}")
    except Exception as e:
        print(f"[ESM-2 EXPORT] ERROR: Quantization failed: {e}")
        return False
    finally:
        # Clean up intermediate unquantized model to save disk space
        if os.path.exists(full_onnx_path):
            try:
                os.remove(full_onnx_path)
            except:
                pass
                
    return True

if __name__ == "__main__":
    success = export_and_quantize()
    sys.exit(0 if success else 1)
