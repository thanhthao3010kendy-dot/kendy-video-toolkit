"""Bounded loudness correction for a mastered delivery candidate."""
import math


def needs_correction(quality, target):
    loudness = quality.get("am_luong_LUFS")
    peak = quality.get("dinh_dB")
    return loudness is not None and math.isfinite(loudness) and (
        abs(loudness - target) > 1.5 or (peak is not None and peak > -0.5)
    )


def correct_delivery(run, ffmpeg_base, candidate, corrected, target, video_duration):
    run(ffmpeg_base() + [
        "-i", str(candidate), "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy",
        "-af", f"loudnorm=I={target}:TP=-1.5:LRA=11:linear=false,aresample=48000,atrim=duration={video_duration:.6f}",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(corrected),
    ])
