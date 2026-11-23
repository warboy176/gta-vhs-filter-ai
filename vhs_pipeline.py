import cv2
import numpy as np

from config import VHS_INTENSITY
from utils import get_video_info, load_video


def apply_vhs_effect(input_path, output_path, intensity=VHS_INTENSITY, label=None, fps_override=None):
    """
    Read input_path frame by frame, burn in scanlines, chromatic aberration,
    signal noise, flicker, and an optional tape-label overlay, then write the
    result to output_path. Returns the number of frames processed.
    """
    cap = load_video(input_path)
    fps, width, height, _ = get_video_info(cap)
    fps = fps_override or fps or 24.0

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    if not writer.isOpened():
        cap.release()
        raise RuntimeError(f"Could not open video writer for {output_path}")

    frame_count = 0
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            processed = _apply_vhs_frame(frame, intensity)
            if label:
                _burn_in_label(processed, label)
            writer.write(processed)
            frame_count += 1
    finally:
        cap.release()
        writer.release()

    return frame_count


def _apply_vhs_frame(frame, intensity):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    rgb = _add_color_bleed(rgb, intensity)
    rgb = _add_scanlines(rgb, intensity)
    rgb = _add_noise(rgb, intensity)
    rgb = _add_flicker(rgb, intensity)
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def _add_scanlines(frame, intensity):
    """Darken every few rows to fake a CRT scanline pattern."""
    if intensity <= 0:
        return frame
    height, width = frame.shape[:2]
    line_spacing = max(2, int(6 - intensity * 4))
    mask = np.zeros((height, width), dtype=bool)
    mask[::line_spacing, :] = True
    darkened = (frame.astype(np.float32) * (1 - intensity * 0.35)).astype(np.uint8)
    out = frame.copy()
    out[mask] = darkened[mask]
    return out


def _add_color_bleed(frame, intensity):
    """Shift red and blue channels in opposite directions for chromatic aberration."""
    offset = int(round(3 * intensity))
    if offset <= 0:
        return frame
    r, g, b = cv2.split(frame)
    r_shifted = np.roll(r, offset, axis=1)
    b_shifted = np.roll(b, -offset, axis=1)
    r = cv2.addWeighted(r, 0.6, r_shifted, 0.4, 0)
    b = cv2.addWeighted(b, 0.6, b_shifted, 0.4, 0)
    return cv2.merge([r, g, b])


def _add_noise(frame, intensity):
    """Blend in blurred random noise to simulate analog signal static."""
    if intensity <= 0:
        return frame
    noise = np.random.randint(0, 255, frame.shape, dtype=np.uint8)
    noise = cv2.GaussianBlur(noise, (3, 3), 0)
    noise_factor = intensity * 0.25
    return cv2.addWeighted(frame, 1 - noise_factor, noise, noise_factor, 0)


def _add_flicker(frame, intensity):
    """Nudge overall brightness up or down slightly, scaled by intensity."""
    if intensity <= 0:
        return frame
    flicker_factor = 1.0 + np.random.uniform(-0.08, 0.08) * intensity
    adjusted = frame.astype(np.float32) * flicker_factor
    return np.clip(adjusted, 0, 255).astype(np.uint8)


def _burn_in_label(frame, label):
    cv2.putText(
        frame, label, (10, frame.shape[0] - 14),
        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (40, 240, 40), 1, cv2.LINE_AA,
    )
