import torch
import sys

print(f"Python: {sys.version}")
print(f"Torch: {torch.__version__}")
try:
    if torch.cuda.is_available():
        print(f"CUDA Available: Yes")
        print(f"Device Count: {torch.cuda.device_count()}")
        print(f"Device Name: {torch.cuda.get_device_name(0)}")
        print(f"Capability: {torch.cuda.get_device_capability(0)}")
        # Check for bf16 support (Ampere+)
        print(f"BF16 Support: {torch.cuda.is_bf16_supported()}")
    else:
        print("CUDA Available: NO")
except Exception as e:
    print(f"Error checking CUDA: {e}")
