"""Conservative opt-in padding for local, untimed narration."""
from pathlib import Path
import re
import subprocess

_END = re.compile(r"silence_end: (-?[0-9.]+)")
_START = re.compile(r"silence_start: (-?[0-9.]+)")


def bounds(log, total):
    """Keep every internal pause; shorten only confirmed file-edge silence."""
    starts, ends = [], []
    for line in log.splitlines():
        if match := _START.search(line):
            starts.append(float(match[1]))
        if match := _END.search(line):
            ends.append(float(match[1]))
    if not starts or len(starts) != len(ends):
        return 0.0, total
    if any(start < -.015 or end < start or (i and start < ends[i - 1])
           for i, (start, end) in enumerate(zip(starts, ends))):
        return 0.0, total
    begin = max(0.0, ends[0] - .08) if starts[0] <= .015 else 0.0
    stop = min(total, starts[-1] + .09) if ends[-1] >= total - .06 else total
    if stop - begin < .60 or begin > .80 or total - stop > 1.4:
        return 0.0, total
    return begin, stop


def trim_edges(path, total):
    """Return original audio when no safely measurable improvement is available."""
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af", "silencedetect=n=-38dB:d=0.12",
         "-f", "null", "-"], capture_output=True, text=True, timeout=20
    )
    if result.returncode:
        return path
    start, stop = bounds(result.stderr, total)
    if total - stop + start < .06:
        return path
    output = Path(path).with_suffix(".tight.wav")
    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(path), "-af",
         f"atrim=start={start:.6f}:end={stop:.6f},asetpts=PTS-STARTPTS", str(output)],
        capture_output=True, timeout=20
    )
    if result.returncode or not output.is_file() or output.stat().st_size <= 2000:
        return path
    return output
