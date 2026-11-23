import os
import sys
import tempfile

import numpy as np

from llm_label import CANNED_LABELS, canned_label, parse_label_reply
from utils import generate_synthetic_clip, load_video
from vhs_pipeline import apply_vhs_effect

# A fixed, labeled stand-in for what a real LLM might reply with. selftest.py
# never calls a real model or the network.
CANNED_MODEL_REPLY = "SUN 3:05AM > REC\nignored extra line"

NUM_FRAMES = 40


def read_all_frames(path):
    cap = load_video(path)
    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)
    cap.release()
    return frames


def check(condition, message):
    if not condition:
        print(f"FAIL: {message}")
        sys.exit(1)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        input_path = os.path.join(tmp, "demo_input.mp4")
        filtered_path = os.path.join(tmp, "demo_vhs.mp4")
        identity_path = os.path.join(tmp, "demo_identity.mp4")

        generate_synthetic_clip(input_path, num_frames=NUM_FRAMES, size=(160, 120), fps=20)
        check(os.path.exists(input_path), "synthetic input clip was not created")

        original_frames = read_all_frames(input_path)
        check(len(original_frames) == NUM_FRAMES, f"expected {NUM_FRAMES} synthetic frames, got {len(original_frames)}")

        frame_count = apply_vhs_effect(input_path, filtered_path, intensity=0.7, label="SELFTEST > REC")
        check(frame_count == NUM_FRAMES, f"pipeline processed {frame_count} frames, expected {NUM_FRAMES}")
        check(os.path.exists(filtered_path), "filtered output was not written")

        filtered_frames = read_all_frames(filtered_path)
        check(len(filtered_frames) == NUM_FRAMES, f"filtered clip has {len(filtered_frames)} frames, expected {NUM_FRAMES}")
        check(filtered_frames[0].shape == original_frames[0].shape, "filtered frame size does not match input")

        diffs = [
            float(np.mean(np.abs(f.astype(np.int16) - o.astype(np.int16))))
            for f, o in zip(filtered_frames, original_frames)
        ]
        avg_diff = sum(diffs) / len(diffs)
        check(avg_diff > 2.0, f"VHS effect barely changed the frames (avg diff {avg_diff:.2f})")
        print(f"intensity=0.7 average pixel difference vs source: {avg_diff:.2f}")

        zero_count = apply_vhs_effect(input_path, identity_path, intensity=0.0, label=None)
        check(zero_count == NUM_FRAMES, "zero-intensity pass dropped frames")
        identity_frames = read_all_frames(identity_path)
        identity_diff = float(np.mean(np.abs(
            identity_frames[5].astype(np.int16) - original_frames[5].astype(np.int16)
        )))
        check(identity_diff < 3.0, f"intensity=0.0 should be a near no-op but avg diff was {identity_diff:.2f}")
        print(f"intensity=0.0 average pixel difference vs source: {identity_diff:.2f}")

        label_clean = parse_label_reply(CANNED_MODEL_REPLY)
        check(label_clean == "SUN 3:05AM > REC", f"label parser mangled a clean canned reply: {label_clean!r}")

        junk_reply = "x" * 80
        fallback = parse_label_reply(junk_reply, fallback_seed="test-seed")
        check(fallback in CANNED_LABELS, f"oversized reply should fall back to a canned label, got {fallback!r}")

        unicode_reply = "▶ REC ★"
        unicode_fallback = parse_label_reply(unicode_reply, fallback_seed="test-seed")
        check(
            unicode_fallback in CANNED_LABELS,
            f"non-ASCII reply should fall back (cv2.putText can't render it), got {unicode_fallback!r}",
        )

        label_no_llm = canned_label("test-seed")
        check(label_no_llm in CANNED_LABELS, "canned_label() returned something outside the canned set")

    print("SELFTEST PASS")


if __name__ == "__main__":
    main()
