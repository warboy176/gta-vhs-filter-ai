import argparse
import os

from config import INPUT_VIDEO, OUTPUT_VIDEO, VHS_INTENSITY
from llm_label import generate_tape_label
from utils import generate_synthetic_clip
from vhs_pipeline import apply_vhs_effect


def build_arg_parser():
    parser = argparse.ArgumentParser(description="Apply a 90s VHS filter to a video. No paid API required.")
    parser.add_argument("--input", default=INPUT_VIDEO, help="path to the input video")
    parser.add_argument("--output", default=OUTPUT_VIDEO, help="path to write the filtered video")
    parser.add_argument("--intensity", type=float, default=VHS_INTENSITY, help="0.0 (off) to 1.0 (heavy)")
    parser.add_argument("--label", default=None, help="exact on-screen tape label text; skips generation")
    parser.add_argument(
        "--use-llm", action="store_true",
        help="generate the tape label with an LLM endpoint instead of the canned default (needs Ollama or FORGE_ENDPOINT)",
    )
    parser.add_argument(
        "--demo", action="store_true",
        help="generate a synthetic sample clip instead of reading --input",
    )
    return parser


def main():
    args = build_arg_parser().parse_args()

    input_path = args.input
    if args.demo:
        input_path = "demo_input.mp4"
        generate_synthetic_clip(input_path)
        print(f"Generated a synthetic demo clip at {input_path} (no GTA footage needed to try this).")

    if not os.path.exists(input_path):
        raise SystemExit(f"Input video not found: {input_path} (use --demo to generate a sample clip)")

    label = args.label if args.label is not None else generate_tape_label(use_llm=args.use_llm)

    frame_count = apply_vhs_effect(input_path, args.output, intensity=args.intensity, label=label)
    print(f"Processed {frame_count} frames -> {args.output} (label: '{label}')")


if __name__ == "__main__":
    main()
