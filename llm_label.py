import random

from config import FORGE_API_KEY, FORGE_ENDPOINT, FORGE_MODEL

CANNED_LABELS = [
    "SAT 11:47PM > REC",
    "BE KIND, REWIND",
    "CH 3 * LIVE",
    "TAPE 2 OF 2 > PLAY",
]

SYSTEM_PROMPT = (
    "You write the on-screen text a 1990s camcorder burns into the corner of a tape. "
    "Reply with ONE short line, under 24 characters, plain ASCII only, in camcorder "
    "style (timestamps, REC/PLAY, channel numbers). No commentary, just the line."
)


def canned_label(seed=None):
    """A deterministic, offline fallback label. Always available, no network."""
    return random.Random(seed).choice(CANNED_LABELS)


def parse_label_reply(reply_text, fallback_seed=None):
    """
    Pull a single clean line out of a chat-completion reply and enforce the
    same length limit the prompt asked for, so a model that ignores
    instructions (extra lines, rambling) can't wreck the overlay.
    """
    if not reply_text:
        return canned_label(fallback_seed)
    line = reply_text.strip().splitlines()[0].strip().strip('"')
    if not line or len(line) > 32 or not line.isascii():
        # cv2.putText only renders ASCII (Hershey fonts); anything else
        # shows up as "?" on the burned-in overlay, so fall back instead.
        return canned_label(fallback_seed)
    return line


def generate_tape_label(scene_hint="street at night", use_llm=True, timeout=8):
    """
    Return a short VHS-style on-screen label. If use_llm is True, tries an
    OpenAI-compatible /chat/completions endpoint (Ollama by default); on any
    failure, or when use_llm is False, falls back to a canned label so the
    filter always works offline.
    """
    if not use_llm:
        return canned_label(scene_hint)

    import requests

    url = FORGE_ENDPOINT.rstrip("/") + "/chat/completions"
    headers = {"Authorization": f"Bearer {FORGE_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": FORGE_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Scene: {scene_hint}"},
        ],
        "temperature": 0.8,
        "max_tokens": 20,
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
        resp.raise_for_status()
        reply = resp.json()["choices"][0]["message"]["content"]
        return parse_label_reply(reply, fallback_seed=scene_hint)
    except Exception:
        return canned_label(scene_hint)
