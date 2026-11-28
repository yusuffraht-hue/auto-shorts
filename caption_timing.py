"""Align known narration text to offline speech recognition without changing the text."""
from difflib import SequenceMatcher
from functools import lru_cache
from math import isfinite
import re
import subprocess


def key(word):
    return re.sub(r"[^\w]", "", word.casefold())


def align(text, recognized, duration):
    words = text.split()
    heard = [(start, end, word) for start, end, word in recognized
             if key(word) and isfinite(start) and isfinite(end) and 0 <= start < end <= duration + .15]
    matched = {}
    matcher = SequenceMatcher(None, list(map(key, words)), [key(word) for _, _, word in heard],
                              autojunk=False)
    for i, j, count in matcher.get_matching_blocks():
        for offset in range(count):
            matched[i + offset] = heard[j + offset][:2]
    if not words or len(matched) / len(words) < .60:
        return []

    result = []
    previous_index, previous_end = -1, 0
    for index, (start, end) in [*sorted(matched.items()), (len(words), (duration, duration))]:
        start = min(start, duration)
        if start < previous_end - .03:
            return []
        gap_size = index - previous_index - 1
        gap = (start - previous_end) / max(gap_size, 1)
        if gap_size and gap <= 0:
            return []
        for offset in range(gap_size):
            begin = previous_end + offset * gap
            result.append((begin, begin + gap, words[previous_index + 1 + offset]))
        if index < len(words):
            result.append((max(previous_end, start), min(end, duration), words[index]))
        previous_index, previous_end = index, min(end, duration)
    return result


@lru_cache(maxsize=1)
def model():
    try:
        from faster_whisper import WhisperModel

        return WhisperModel("tiny.en", device="cpu", compute_type="int8", cpu_threads=2)
    except Exception as error:
        print(f"Caption recognition unavailable ({type(error).__name__})")
        return None


def timings(path, text, duration):
    engine = model()
    if engine is None:
        return []
    try:
        import numpy

        pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le",
                                       "-ar", "16000", "-ac", "1", "-"], timeout=20)
        audio = numpy.frombuffer(pcm, dtype="<f4")
        segments, _ = engine.transcribe(audio, language="en", beam_size=2,
                                        word_timestamps=True, condition_on_previous_text=False)
        heard = [(word.start, word.end, word.word) for segment in segments for word in segment.words or []]
        return align(text, heard, duration)
    except Exception as error:
        print(f"Caption recognition failed ({type(error).__name__})")
        return []
