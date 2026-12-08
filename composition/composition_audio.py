"""Shared audio policy for named, already-reviewed composition trials only."""
VOICE=["-af","loudnorm=I=-16:TP=-2:LRA=11,aresample=44100,"
             "alimiter=limit=0.65:level=0:latency=1,apad"]

def adjustment(kind,shot,frames):
    if kind not in {"world","kingdom","mystery","analysis"}:
        return None
    if kind=="mystery" and shot is not None:
        from mystery_bell_plan import chime_timing
        cue=chime_timing(shot,frames)
        if cue and cue[1]>=.08:
            start,length=cue
            sound=("aevalsrc=(sin(2*PI*1120*t)+.23*sin(2*PI*1756*t))*exp(-11*t)"
                   f":s=44100:d={length:.6f}")
            return ["-f","lavfi","-i",sound],[
                "-filter_complex",
                "[1:a]loudnorm=I=-16:TP=-2:LRA=11,aresample=44100,apad[voice];"
                f"[2:a]volume=0.085,afade=d=0.012,adelay={round(start*1000)}:all=1[cue];"
                "[voice][cue]amix=inputs=2:duration=first:normalize=0,"
                "alimiter=limit=0.65:level=0:latency=1[audio]",
                "-map","0:v","-map","[audio]",
            ]
    return [],VOICE.copy()


def finishing_check(path):
    # One verified attenuation if post-AAC reconstruction requires it; video is copied.
    from ferry_preview_plan import ensure_audio_headroom
    return ensure_audio_headroom(path)
