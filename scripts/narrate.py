"""Record draft narration and its word times: motion narrate <script.json> [...]

The script is a list of lines:    [{"id": "open", "text": "This is where it starts."}]
or, to respell names for the voice: {"say": {"Nguyen": "Win"}, "lines": [...]}

Writes narration.wav, and timing.json with every word's time on the film clock. Each line is
transcribed back and compared with the script, so a dropped word is caught before you animate to it.
Voices are synthetic (Kokoro-82M). A person still has to listen.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
from pathlib import Path

SR = 24000


def words(s: str) -> list[str]:
    return re.sub(r"[^a-z0-9' ]", " ", s.lower()).split()


def main() -> int:
    ap = argparse.ArgumentParser(prog="motion narrate", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", type=Path)
    ap.add_argument("--out", type=Path, help="folder for the results (default: beside the script)")
    ap.add_argument("--voice", default="af_heart", help="a Kokoro voice; a* is American English, b* British")
    ap.add_argument("--speed", type=float, default=0.98)
    ap.add_argument("--lead", type=float, default=0.6, help="seconds before the first line")
    ap.add_argument("--gap", type=float, default=0.75, help="seconds between lines")
    ap.add_argument("--tail", type=float, default=2.2, help="seconds after the last line")
    ap.add_argument("--min-match", type=float, default=0.8, help="report lines heard less exactly than this (0-1)")
    a = ap.parse_args()
    if a.voice[0] not in "ab":
        ap.error("only English voices (a*, b*) can be checked against the script")
    data = json.loads(a.script.read_text())
    lines, say = (data, {}) if isinstance(data, list) else (data["lines"], data.get("say", {}))
    if not lines:
        ap.error("the script has no lines")
    out = a.out or a.script.parent
    out.mkdir(parents=True, exist_ok=True)

    import espeakng_loader
    if len(espeakng_loader.get_data_path()) > 150:  # espeak-ng cuts its data path off at about 160 characters
        ap.error("this project's folder path is too long for the voice library; move it somewhere shorter")
    import numpy as np
    import soundfile as sf
    from faster_whisper import WhisperModel
    from kokoro import KPipeline

    tts = KPipeline(lang_code=a.voice[0], repo_id="hexgrad/Kokoro-82M")
    asr = WhisperModel("small.en", device="cpu", compute_type="int8")
    silence = lambda s: np.zeros(int(s * SR), "float32")
    track, t, timing, doubts = [silence(a.lead)], a.lead, [], []
    for i, line in enumerate(lines):
        spoken = line["text"]
        for k, v in say.items():
            spoken = re.sub(rf"\b{re.escape(k)}\b", lambda _: v, spoken)
        take = np.concatenate([np.asarray(r.audio) for r in tts(spoken, voice=a.voice, speed=a.speed)]).astype("float32")
        # pass samples, not a path: faster-whisper's file decoder trips over newer PyAV releases
        pcm = np.interp(np.arange(0, len(take), SR / 16000), np.arange(len(take)), take).astype("float32")
        heard = [w for s in asr.transcribe(pcm, language="en", word_timestamps=True)[0] for w in s.words]
        text = "".join(w.word for w in heard).strip()
        match = max(difflib.SequenceMatcher(None, words(x), words(text)).ratio() for x in (line["text"], spoken))
        length = len(take) / SR
        print(f"  {line['id']:12}{t:7.2f}s  match {match:.2f}  {text}")
        if match < a.min_match:
            doubts.append(line["id"])
        timing.append({"id": line["id"], "start": round(t, 2), "end": round(t + length, 2),
                       "words": [[w.word.strip(), round(t + w.start, 2)] for w in heard]})
        rest = a.gap if i < len(lines) - 1 else a.tail
        track += [take, silence(rest)]
        t += length + rest
    full = np.concatenate(track)
    sf.write(out / "narration.wav", full / max(np.abs(full).max(), 1e-6) * 0.85, SR)
    (out / "timing.json").write_text(json.dumps(
        {"voice": a.voice, "duration": round(len(full) / SR, 2), "lines": timing}, indent=1, ensure_ascii=False) + "\n")
    print(f"  -> {out / 'narration.wav'}, {out / 'timing.json'} ({len(full) / SR:.1f}s)")
    if doubts:
        print(f"  !! listen to these lines, they were not heard as written: {', '.join(doubts)}")
    return 1 if doubts else 0


if __name__ == "__main__":
    raise SystemExit(main())
