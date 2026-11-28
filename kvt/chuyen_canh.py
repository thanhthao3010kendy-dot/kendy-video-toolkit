"""Filters and output verification for frame-counted cuts."""
from fractions import Fraction
import json
import math
import os
import re

from timeline import VERSION, frame_time, validate_subtitle_marks


_FILTER = re.compile(r"^\[Parsed_xfade(?:_\d+)?(?: @ [^\]]+)?\]", re.IGNORECASE)
_MISSING = re.compile(r"\bNo such filter:\s*['\"]xfade['\"]", re.IGNORECASE)
_CAUSE = re.compile(
    r"\b1/0\b|division by zero|invalid transition|"
    r"(?:timebases?|frame rates?|fps).*(?:match|invalid|different|constant|mismatch)|"
    r"constant frame rate|common timebase",
    re.IGNORECASE,
)
_ERROR = re.compile(r"\b(?:error|failed|invalid)\b", re.IGNORECASE)


def match_xfade_error_line(stderr):
    generic = None
    for raw_line in stderr.splitlines():
        line = raw_line.strip()
        if _FILTER.match(line):
            if _CAUSE.search(line):
                return line
            if generic is None and _ERROR.search(line):
                generic = line
        elif generic is None and _MISSING.search(line):
            generic = line
    return generic


def is_xfade_error(stderr):
    return match_xfade_error_line(stderr) is not None


def publish_render(video, timeline, subtitles=None, *, invalidate_completion=None):
    """Replace prepared outputs after validation, with cache invalidated first."""
    files = (video, timeline) if subtitles is None else (video, timeline, subtitles)
    for staged, _ in files:
        if staged.is_symlink() or not staged.is_file() or staged.stat().st_size == 0:
            raise ValueError(f"Tệp bàn giao không hợp lệ: {staged.name}.")

    plan = json.loads(timeline[0].read_text("utf-8"))
    if not isinstance(plan, dict) or plan.get("schema_version") != VERSION or plan.get("trang_thai") != "da_xac_nhan":
        raise ValueError("Timeline bàn giao chưa được xác nhận.")
    try:
        verify(plan, plan["khung_da_xac_nhan"], plan["hinh_giay"], plan["tieng_giay"])
    except (KeyError, TypeError, ZeroDivisionError) as exc:
        raise ValueError("Timeline bàn giao thiếu số đo hợp lệ.") from exc

    if subtitles is not None:
        validate_subtitle_marks(json.loads(subtitles[0].read_text("utf-8")), plan)

    try:
        if invalidate_completion is not None:
            invalidate_completion()
        for staged, final in files:
            os.replace(staged, final)
    except OSError as exc:
        raise ValueError(f"Bàn giao tệp chưa hoàn tất: {exc}") from exc


def verify(plan, frames, video_seconds, audio_seconds):
    rate = Fraction(*plan["fps"])
    expected_frames = plan["tong_khung"]
    expected = float(expected_frames / rate)
    tolerance = max(0.05, float(1 / rate))
    measurements = (video_seconds, audio_seconds)
    if (type(frames) is not int or expected_frames <= 0 or frames != expected_frames
            or not all(math.isfinite(value) and value > 0 for value in measurements)
            or max(abs(video_seconds - audio_seconds), *(abs(value - expected) for value in measurements)) > tolerance):
        raise ValueError(
            f"Timeline chưa xác nhận: khung thực tế/dự kiến={frames}/{expected_frames}; "
            f"hình={video_seconds:.6f}s, tiếng={audio_seconds:.6f}s, dự kiến={expected:.6f}s, "
            f"ngưỡng lệch thời lượng={tolerance:.6f}s."
        )
    measurements = {"khung_du_kien": expected_frames,
            "khung_da_xac_nhan": frames, "so_khung_da_doc": frames,
            "hinh_giay": video_seconds, "tieng_giay": audio_seconds,
            "chenh_hinh_tieng_giay": abs(video_seconds - audio_seconds)}
    return {**plan, **measurements, "so_do": measurements, "trang_thai": "da_xac_nhan"}


def segment_filters(index, entry, rate, fade_edges):
    start, end = entry["nguon_giay"]
    frames = entry["so_khung_chuan"]
    first, last = entry["ra_khung"]
    samples = frame_time(last, rate, 48000) - frame_time(first, rate, 48000)
    duration = float(frames / rate)
    fps = f"{rate.numerator}/{rate.denominator}"
    video = (f"[0:v]trim=start={start}:end={end},setpts=PTS-{start}/TB,"
             f"fps={fps}:start_time=0,format=yuv420p,tpad=stop_mode=clone:stop={frames},"
             f"trim=end_frame={frames}[v{index}]")
    fade = min(0.012, duration / 2)
    edges = (f",afade=t=in:d={fade:.6f},afade=t=out:st={duration-fade:.6f}:d={fade:.6f}"
             if fade_edges else "")
    audio = (f"[0:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS,aresample=48000,"
             f"apad=whole_len={samples},atrim=end_sample={samples}{edges}[a{index}]")
    return video, audio
