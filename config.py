import os

# Paths and defaults for the VHS filter CLI. Everything here can be overridden
# with an environment variable so the pipeline never needs code changes to run
# against a different clip.
INPUT_VIDEO = os.getenv("INPUT_VIDEO", "input.mp4")
OUTPUT_VIDEO = os.getenv("OUTPUT_VIDEO", "output_vhs.mp4")

# 0.0 = no effect at all, 1.0 = heavy worn-tape look.
VHS_INTENSITY = float(os.getenv("VHS_INTENSITY", "0.7"))

FFMPEG_PATH = os.getenv("FFMPEG_PATH", "ffmpeg")

# Optional LLM used only to write the on-screen camcorder label text.
# Defaults target a local Ollama server; point FORGE_ENDPOINT at any
# OpenAI-compatible /chat/completions endpoint to use something else.
FORGE_ENDPOINT = os.getenv("FORGE_ENDPOINT", "http://localhost:11434/v1")
FORGE_MODEL = os.getenv("FORGE_MODEL", "llama3.2")
FORGE_API_KEY = os.getenv("FORGE_API_KEY", "ollama")
