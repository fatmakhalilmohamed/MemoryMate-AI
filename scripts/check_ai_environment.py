"""Report the local AI environment without modifying it."""

from __future__ import annotations

import importlib.util
import platform
import shutil
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version

PACKAGES = {
    "torch": "torch", "torchvision": "torchvision", "torchaudio": "torchaudio",
    "transformers": "transformers", "accelerate": "accelerate",
    "langchain": "langchain", "langchain-core": "langchain_core",
    "langchain-community": "langchain_community", "langchain-huggingface": "langchain_huggingface",
    "sentence-transformers": "sentence_transformers", "faiss-cpu": "faiss", "pypdf": "pypdf",
}


def status(package: str, import_name: str) -> str:
    if importlib.util.find_spec(import_name) is None:
        return "Not installed"
    try:
        return version(package)
    except PackageNotFoundError:
        return "Installed"


def main() -> None:
    print("=" * 60)
    print("MEMORYMATE AI ENVIRONMENT CHECK")
    print("=" * 60)
    print("Python:", platform.python_version())
    print("Executable:", sys.executable)
    for package, import_name in PACKAGES.items():
        print(f"{package}: {status(package, import_name)}")
    executable = shutil.which("nvidia-smi")
    if executable:
        result = subprocess.run(
            [executable, "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=15,
        )
        print("GPU:", result.stdout.strip() or result.stderr.strip())
    else:
        print("GPU: nvidia-smi not found")
    if importlib.util.find_spec("torch"):
        import torch
        print("CUDA available:", torch.cuda.is_available())
        print("Torch CUDA build:", torch.version.cuda)
        if torch.cuda.is_available():
            print("CUDA device:", torch.cuda.get_device_name(0))


if __name__ == "__main__":
    main()
