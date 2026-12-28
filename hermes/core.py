"""Immutable configuration and deterministic frame generation.

All example values are synthetic. No network or physical device is needed.
Coordinates use LED pixels rather than screen pixels.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import math

WIDTH, HEIGHT = 512, 32
MODES = ("market", "scoreboard", "countdown", "message", "aquarium", "riverfront")
COLORS = {"market": "#7af3bd", "scoreboard": "#ffce79",
          "countdown": "#8ed6ff", "message": "#f4f6ff",
          "aquarium": "#5ddbd2", "riverfront": "#a7b9ff"}


@dataclass(frozen=True)
class Settings:
    """Immutable settings shared by both local adapters."""
    mode: str = "market"
    message: str = "HELLO FROM HERMES"
    duration: int = 8

    @classmethod
    def from_mapping(cls, data):
        """Reject malformed settings rather than silently coercing input."""
        if not isinstance(data, dict) or set(data) - {"mode", "message", "duration"}:
            raise ValueError("Expected mode, message and/or duration.")
        mode = data.get("mode", "market")
        message = data.get("message", "HELLO FROM HERMES")
        duration = data.get("duration", 8)
        if not isinstance(mode, str) or mode not in MODES:
            raise ValueError("Unknown display mode.")
        if not isinstance(message, str) or not 1 <= len(message) <= 96:
            raise ValueError("Message must contain 1–96 characters.")
        if any(not 32 <= ord(char) <= 126 for char in message):
            raise ValueError("Use printable ASCII characters.")
        if type(duration) is not int or not 2 <= duration <= 60:
            raise ValueError("Duration must be an integer from 2 to 60 seconds.")
        return cls(mode, message, duration)


def active_mode(playlist, elapsed, seconds_per_mode):
    """Select the active playlist item using elapsed time, not wall time."""
    if not playlist or any(mode not in MODES for mode in playlist):
        raise ValueError("A non-empty playlist of known modes is required.")
    if not 2 <= seconds_per_mode <= 60 or not math.isfinite(elapsed) or elapsed < 0:
        raise ValueError("Invalid playlist timing.")
    return playlist[int(elapsed // seconds_per_mode) % len(playlist)]


def frame(settings, elapsed=0, now=None):
    """Return a device-independent drawing model for an LED frame.

    This representation can be rendered by a browser or a future hardware
    adapter. The clock is injectable to make countdown tests reproducible.
    """
    if not math.isfinite(elapsed) or elapsed < 0:
        raise ValueError("Elapsed time must be finite and nonnegative.")
    mode = settings.mode
    if mode == "market":
        # Public company symbols are real; all displayed percentage changes are invented.
        label, value, sub = "CINCY DEMO", "PG +1.24%  |  KR -0.82%", "FITB +2.15%   CTAS +0.31%   CINF -0.45%"
    elif mode == "scoreboard":
        # Real team names, invented example results. No league logos or live records.
        label, value, sub = "CINCY DEMO", "BENGALS 24 : 17  |  REDS 5 : 3", "BEARCATS 72 : 66  |  FC CINCINNATI 2 : 1  •  SIMULATED"
    elif mode == "countdown":
        now = now or datetime.now(timezone.utc)
        target = datetime(2030, 1, 1, tzinfo=timezone.utc)
        seconds = max(0, int((target - now).total_seconds()))
        days, seconds = divmod(seconds, 86400)
        hours, seconds = divmod(seconds, 3600)
        minutes, seconds = divmod(seconds, 60)
        label, value, sub = "COUNTDOWN", f"{days}D {hours:02}H {minutes:02}M {seconds:02}S", "DEMO EVENT  •  UTC"
    elif mode == "aquarium":
        label, value, sub = "AQUARIUM", "Ambient underwater scene", "Original animated pixel art"
    elif mode == "riverfront":
        label, value, sub = "RIVERFRONT", "Cincinnati-inspired night skyline", "Original stylized scene"
    else:
        label, value, sub = "MESSAGE", settings.message, "LOCAL TEXT  •  OFFLINE"
    # Text wraps across the display, with an empty gap before repetition.
    text_width = len(value) * 9
    offset = 116 if text_width <= WIDTH - 132 else WIDTH - (int(elapsed * 35) % (WIDTH + text_width + 32))
    return {"width": WIDTH, "height": HEIGHT, "mode": mode,
            "label": label, "value": value, "detail": sub,
            "accent": COLORS[mode], "offset": offset}
