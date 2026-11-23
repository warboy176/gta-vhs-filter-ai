import cv2
import numpy as np


def load_video(video_path):
    """Open a video file and return the OpenCV capture object."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Failed to open video file: {video_path}")
    return cap


def get_video_info(cap):
    """Return (fps, width, height, frame_count) for an open capture."""
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    return fps, width, height, frame_count


def generate_synthetic_clip(output_path, num_frames=60, size=(320, 240), fps=24):
    """
    Render a short clip of a dusk street scene (gradient sky, skyline, road,
    a driving car) standing in for real gameplay footage. Used by --demo and
    by selftest.py so nobody needs copyrighted GTA footage to see the filter
    work.
    """
    width, height = size
    horizon = int(height * 0.55)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    if not writer.isOpened():
        raise RuntimeError(f"Could not open video writer for {output_path}")

    # Precompute a dusk sky gradient (dark purple -> orange near the horizon).
    sky_top = np.array([60, 20, 10], dtype=np.float32)    # BGR
    sky_bottom = np.array([40, 110, 220], dtype=np.float32)
    sky = np.zeros((horizon, width, 3), dtype=np.uint8)
    for y in range(horizon):
        t = y / max(1, horizon - 1)
        sky[y, :] = (sky_top * (1 - t) + sky_bottom * t).astype(np.uint8)

    # A few building silhouettes against the skyline, fixed per clip.
    rng = np.random.RandomState(7)
    buildings = []
    x = 0
    while x < width:
        bw = int(rng.randint(18, 42))
        bh = int(rng.randint(20, horizon - 10))
        buildings.append((x, bw, bh))
        x += bw + rng.randint(4, 14)

    sun_cx, sun_cy, sun_r = int(width * 0.78), int(horizon * 0.45), max(10, height // 14)

    for i in range(num_frames):
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        frame[:horizon, :] = sky
        cv2.circle(frame, (sun_cx, sun_cy), sun_r, (60, 170, 250), -1)

        for bx, bw, bh in buildings:
            top = horizon - bh
            cv2.rectangle(frame, (bx, top), (bx + bw, horizon), (25, 15, 15), -1)

        frame[horizon:, :] = (35, 35, 35)
        dash_w, gap = 22, 18
        dash_phase = (i * 6) % (dash_w + gap)
        for dx in range(-dash_phase, width, dash_w + gap):
            cv2.rectangle(frame, (dx, horizon + (height - horizon) // 2 - 2),
                          (dx + dash_w, horizon + (height - horizon) // 2 + 2), (210, 210, 210), -1)

        progress = i / max(1, num_frames - 1)
        cx = int(progress * (width - 60)) + 30
        car_y = height - int((height - horizon) * 0.4)
        cv2.rectangle(frame, (cx - 22, car_y - 12), (cx + 22, car_y + 10), (20, 20, 200), -1)
        cv2.rectangle(frame, (cx - 12, car_y - 20), (cx + 12, car_y - 12), (160, 160, 40), -1)
        cv2.circle(frame, (cx - 14, car_y + 10), 5, (10, 10, 10), -1)
        cv2.circle(frame, (cx + 14, car_y + 10), 5, (10, 10, 10), -1)

        writer.write(frame)

    writer.release()
    return output_path
