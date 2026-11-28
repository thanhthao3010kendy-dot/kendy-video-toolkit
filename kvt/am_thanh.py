"""Bounded loudness correction for a mastered delivery candidate."""
import math


def needs_correction(quality, target):
    loudness = quality.get("am_luong_LUFS")
    peak = quality.get("dinh_dB")
    return loudness is not None and math.isfinite(loudness) and (
        abs(loudness - target) > 1.5 or (peak is not None and peak > -0.5)
    )


def correct_delivery(run, ffmpeg_base, candidate, corrected, target, video_duration, peak=-1.5):
    run(ffmpeg_base() + [
        "-i", str(candidate), "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy",
        "-af", f"loudnorm=I={target}:TP={peak}:LRA=11:linear=false,aresample=48000,atrim=duration={video_duration:.6f}",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(corrected),
    ])


def mix_effects(run, ffmpeg_base, source, chain, effects, duration, output):
    """Add SFX after voice-driven music ducking, before loudness normalization."""
    inputs = ["-i", source]
    filters = [f"[0:a]{chain},aformat=sample_rates=48000:channel_layouts=stereo[base]"]
    for index, effect in enumerate(effects, 1):
        start = float(effect.get("bat_dau", 0))
        level = float(effect.get("db", -12))
        if not (0 <= start < duration and math.isfinite(level) and effect.get("tep")):
            raise ValueError("SFX cần tệp, mốc trong phần thân video và mức dB hữu hạn.")
        inputs.extend(["-i", effect["tep"]])
        filters.append(f"[{index}:a]aresample=48000,aformat=channel_layouts=stereo,"
                       f"asetpts=PTS-STARTPTS,volume={level}dB,"
                       f"adelay={round(start * 48000)}S:all=1[s{index}]")
    labels = "[base]" + "".join(f"[s{i}]" for i in range(1, len(effects) + 1))
    filters.append(f"{labels}amix=inputs={len(effects)+1}:duration=first:normalize=0[out]")
    run(ffmpeg_base() + inputs + ["-filter_complex", ";".join(filters), "-map", "[out]",
                                  "-c:a", "pcm_f32le", str(output)])
