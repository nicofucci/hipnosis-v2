import torchaudio as ta
from chatterbox.tts import ChatterboxTTS
import os

print("Starting Chatterbox verification...")

# Force CPU if CUDA not available (though we're downloading cuda libs, we might not have a GPU)
import torch
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

try:
    print("Loading model...")
    model = ChatterboxTTS.from_pretrained(device=device)
    
    text = "Hello, Chatterbox is installed correctly."
    print(f"Generating audio for: '{text}'")
    
    wav = model.generate(text)
    
    output_path = "verification_output.wav"
    ta.save(output_path, wav, model.sr)
    
    if os.path.exists(output_path):
        print(f"Success! Audio saved to {output_path}")
        print("Installation Verified.")
    else:
        print("Error: Output file not found after generation.")
        
except Exception as e:
    print(f"Verfication Failed: {e}")
    import traceback
    traceback.print_exc()
