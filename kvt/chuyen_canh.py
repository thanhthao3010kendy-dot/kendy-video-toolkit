"""Filters and output verification for frame-counted cuts."""
from fractions import Fraction
import math
import re

from timeline import frame_time


def is_xfade_error(stderr):
    return bool(re.search(r"\[Parsed_xfade(?:_\d+)?(?: @ [^\]]+)?\]", stderr)
                or "No such filter: 'xfade'" in stderr)


def verify(plan, frames, video_seconds, audio_seconds):
    rate = Fraction(*plan["fps"])
    expected_frames = plan["tong_khung"]
    expected = float(expected_frames / rate)
    tolerance = max(0.05, float(1 / rate))
    measurements = (video_seconds, audio_seconds)
    if (frames != expected_frames or not all(math.isfinite(value) for value in measurements)
            or max(abs(video_seconds - audio_seconds), *(abs(value - expected) for value in measurements)) > tolerance):
        raise ValueError(
            f"Timeline chưa xác nhận: khung thực tế/dự kiến={frames}/{expected_frames}; "
            f"hình={video_seconds:.6f}s, tiếng={audio_seconds:.6f}s, dự kiến={expected:.6f}s, "
            f"ngưỡng lệch thời lượng={tolerance:.6f}s."
        )
    return {**plan, "trang_thai": "da_xac_nhan", "khung_du_kien": expected_frames,
            "khung_da_xac_nhan": frames, "so_khung_da_doc": frames,
            "hinh_giay": video_seconds, "tieng_giay": audio_seconds,
            "chenh_hinh_tieng_giay": abs(video_seconds - audio_seconds)}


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
