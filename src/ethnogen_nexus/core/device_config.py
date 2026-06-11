# src/ethnogen_nexus/core/device_config.py
import os
import sys
from dataclasses import dataclass

@dataclass(frozen=True)
class DeviceConfig:
    profile: str
    torch_device: str
    vina_binary: str
    batch_size_cap: int
    esm2_on_gpu: bool
    interactive_mode: bool
    legacy_poc_dir: str

def resolve_config() -> DeviceConfig:
    # Resolve the deployment profile
    profile = os.environ.get("DEPLOYMENT_PROFILE", "LOCAL_WIN").upper()
    
    # Resolve the absolute path of the legacy PoC directory
    legacy_poc_dir = os.environ.get("LEGACY_POC_DIR", "D:\\EthnoGen")
    
    # Resolve correct Vina binary depending on OS
    is_windows = sys.platform.startswith("win")
    default_vina = "vina.exe" if is_windows else "vina"

    if profile == "LOCAL_WIN":
        return DeviceConfig(
            profile="LOCAL_WIN",
            torch_device="cuda",
            vina_binary=default_vina,
            batch_size_cap=16,
            esm2_on_gpu=False,      # ALWAYS CPU for ESM-2 to conserve VRAM
            interactive_mode=True,
            legacy_poc_dir=legacy_poc_dir,
        )
    elif profile == "HPC_INTEL":
        return DeviceConfig(
            profile="HPC_INTEL",
            torch_device="cpu",     # IPEX CPU optimization assumed
            vina_binary="vina",     # Linux binary assumed in cluster
            batch_size_cap=256,
            esm2_on_gpu=False,
            interactive_mode=False,
            legacy_poc_dir=legacy_poc_dir,
        )
    else:
        # Fallback configuration
        return DeviceConfig(
            profile="LOCAL_WIN",
            torch_device="cpu",
            vina_binary=default_vina,
            batch_size_cap=16,
            esm2_on_gpu=False,
            interactive_mode=True,
            legacy_poc_dir=legacy_poc_dir,
        )
