"""Check delivery candidates before replacing an MP4."""
from pathlib import Path


def decode_video(run, ffmpeg_base, candidate):
    run(ffmpeg_base() + ["-xerror", "-i", str(candidate), "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"])


def report_path(output):
    return Path(output).with_suffix(".kiem-tra.json")
