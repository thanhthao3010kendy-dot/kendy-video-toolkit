"""Check delivery candidates before replacing an MP4."""
from pathlib import Path


def decode_video(run, ffmpeg_base, candidate):
    run(ffmpeg_base() + ["-xerror", "-i", str(candidate), "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"])


def report_path(output):
    return Path(output).with_suffix(".kiem-tra.json")


def detect_picture(run, ffmpeg_base, video, settings):
    """Detect intervals and subtract only intentional windows of the same kind."""
    import re

    black = float(settings.get("den_giay", 0.4))
    freeze = float(settings.get("dung_giay", 1.5))
    if not (0 < black < float("inf") and 0 < freeze < float("inf")):
        raise ValueError("Ngưỡng dò hình phải hữu hạn và lớn hơn 0.")
    windows = settings.get("chu_dich", [])
    for window in windows:
        if window["loai"] not in ("khung_den", "dung_hinh") or not (
            0 <= window["bat_dau"] < window["ket_thuc"] < float("inf")
        ):
            raise ValueError("Khoảng hình có chủ đích không hợp lệ.")

    result = run(ffmpeg_base() + [
        "-loglevel", "info", "-i", str(video), "-an", "-vf",
        f"blackdetect=d={black},freezedetect=d={freeze},metadata=mode=print",
        "-f", "null", "-",
    ])
    duration = settings["thoi_luong"]
    findings = []
    for kind, prefix, minimum in (
        ("khung_den", "black", black), ("dung_hinh", "freeze", freeze)
    ):
        start = None
        pattern = rf"lavfi\.{prefix}_(start|end)=([\d.]+)"
        intervals = []
        for edge, value in re.findall(pattern, result.stderr):
            if edge == "start":
                start = float(value)
            elif start is not None:
                intervals.append((start, float(value)))
                start = None
        if start is not None:
            intervals.append((start, duration))
        for left, right in intervals:
            remaining = [(left, min(right, duration))]
            for window in windows:
                if window["loai"] == kind:
                    lo, hi = window["bat_dau"], window["ket_thuc"]
                    remaining = [(a, b) for l, r in remaining
                                 for a, b in ((l, min(r, lo)), (max(l, hi), r)) if a < b]
            findings.extend({"loai": kind, "bat_dau": a, "ket_thuc": b}
                            for a, b in remaining if b - a >= minimum)
    return sorted(findings, key=lambda item: item["bat_dau"])
