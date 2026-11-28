"""Frame-based timeline for the confirmed cut."""
from fractions import Fraction
import math


VERSION = 2
ALGORITHM_VERSION = 5


def plan(segments, rate, overlaps, fallback=None, *, source_timebase=None):
    cursor = 0
    entries, joins = [], []
    for index, segment in enumerate(segments):
        frames = max(1, round((segment.end - segment.start) * rate))
        if index:
            overlap = overlaps[index - 1]
            cursor -= overlap
            joins.append({
                "bat_dau_khung": cursor,
                "chong_khung": overlap,
                "actual_overlap_sec": float(overlap / rate),
                "thuc_te": "fade" if overlap else "noi_thang",
            })
        entries.append({
            "nguon_giay": [segment.start, segment.end],
            "so_khung_chuan": frames,
            "ra_khung": [cursor, cursor + frames],
        })
        cursor += frames
    if source_timebase is not None:
        for entry in entries:
            entry["timebase_nguon"] = [source_timebase.numerator, source_timebase.denominator]
    return {
        "schema_version": VERSION,
        "trang_thai": "du_kien",
        "fps": [rate.numerator, rate.denominator],
        "tan_so_mau": 48000,
        "doan": entries,
        "diem_noi": joins,
        "tong_khung": cursor,
        "khung_du_kien": cursor,
        "khung_da_xac_nhan": None,
        "so_do": {"khung_du_kien": cursor, "khung_da_xac_nhan": None},
        "ly_do_fallback": fallback,
    }


def frame_time(frame, rate, units):
    """Round an absolute frame position once into the destination time unit."""
    return round(Fraction(frame) * units / rate)


def _output_ranges(event, confirmed, exclusive):
    rate = Fraction(*confirmed["fps"])
    kind = event["kieu_neo"]
    if kind == "theo_diem_noi":
        index = event["diem_noi"]
        if not 0 <= index < len(confirmed["diem_noi"]):
            raise ValueError("Chỉ số điểm nối ngoài timeline.")
        join = confirmed["diem_noi"][index]
        if event.get("chi_khi") and event["chi_khi"] != join["thuc_te"]:
            return
        start, end = event["offset_khung"]
        anchor = join["bat_dau_khung"]
        yield Fraction(anchor + start) / rate, Fraction(anchor + end) / rate
    elif kind == "theo_video_xuat":
        start, end = event["ra_khung"]
        yield Fraction(start) / rate, Fraction(end) / rate
    elif kind == "theo_nguon":
        start, end = (Fraction(value, 1_000_000) for value in event["nguon_us"])
        joins = confirmed["diem_noi"]
        for index, entry in enumerate(confirmed["doan"]):
            source, source_end = (Fraction(str(value)) for value in entry["nguon_giay"])
            first, last = entry["ra_khung"]
            left = max(start, source)
            right = min(end, source_end, source + Fraction(last - first) / rate)
            if left >= right:
                continue
            output_start = Fraction(first) / rate + left - source
            output_end = Fraction(first) / rate + right - source
            if exclusive and index:
                incoming = joins[index - 1]["chong_khung"]
                output_start = max(output_start, Fraction(first + incoming // 2) / rate)
            if exclusive and index < len(joins):
                outgoing = joins[index]
                switch = outgoing["bat_dau_khung"] + outgoing["chong_khung"] // 2
                output_end = min(output_end, Fraction(switch) / rate)
            yield output_start, output_end
    else:
        raise ValueError(f"Kiểu neo timeline không hỗ trợ: {kind}")


def map_event(event, confirmed):
    """Map one source event into zero or more half-open output intervals."""
    if confirmed["trang_thai"] != "da_xac_nhan":
        raise ValueError("Cần timeline đã xác nhận để ánh xạ sự kiện.")
    rate = Fraction(*confirmed["fps"])
    total = Fraction(confirmed["tong_khung"]) / rate
    mapped = []
    for start, end in _output_ranges(event, confirmed, event.get("loai") == "phu_de"):
        start, end = max(start, 0), min(end, total)
        if start >= end:
            continue
        mapped.append({
            **event,
            "moc_ra_khung": [round(start * rate), round(end * rate)],
            "moc_ra_ms": [round(start * 1000), round(end * 1000)],
            "moc_ra_mau": [round(start * confirmed["tan_so_mau"]), round(end * confirmed["tan_so_mau"])],
        })
    return mapped


def remap_words(transcript, confirmed):
    result = []
    for line in transcript:
        words = []
        for word in line["words"]:
            event = {"loai": "phu_de", "kieu_neo": "theo_nguon",
                     "nguon_us": [round(word["s"] * 1_000_000), round(word["e"] * 1_000_000)]}
            for interval in map_event(event, confirmed):
                start, end = interval["moc_ra_ms"]
                if start < end:
                    words.append({**word, "s": start / 1000, "e": end / 1000})
        if words:
            words.sort(key=lambda word: word["s"])
            result.append({"s": words[0]["s"], "e": max(word["e"] for word in words),
                           "text": " ".join(word["w"] for word in words), "words": words})
    return sorted(result, key=lambda line: line["s"])


def validate_subtitle_marks(cues, confirmed):
    """Validate the remapped word intervals before publishing a cut."""
    duration_ms = frame_time(confirmed["tong_khung"], Fraction(*confirmed["fps"]), 1000)
    if not isinstance(cues, list):
        raise ValueError("Tệp mốc phụ đề phải chứa danh sách đoạn.")
    for cue in cues:
        if not isinstance(cue, dict) or not isinstance(cue.get("words"), list):
            raise ValueError("Tệp mốc phụ đề không hợp lệ.")
        for item in [cue, *cue["words"]]:
            if not isinstance(item, dict):
                raise ValueError("Mục phụ đề không hợp lệ.")
            start, end = item.get("s"), item.get("e")
            if (
                not all(type(value) in (int, float) and math.isfinite(value) for value in (start, end))
                or not 0 <= start < end <= duration_ms / 1000
            ):
                raise ValueError("Mốc phụ đề nằm ngoài timeline đã xác nhận.")
