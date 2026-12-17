# File paths and sample rate
from pathlib import Path

srate = 22050

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

DEFAULT_AUDIO = str(ASSETS_DIR / "tomsdiner_mono.wav")
DEFAULT_MIDI = str(ASSETS_DIR / "FINAL_MIDI.mid")