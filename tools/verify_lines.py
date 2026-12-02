#!/usr/bin/env python3
"""Schnellprüfung Null-Fehler (2.12.2026).

Modell EINMAL laden (whisper large-v3), jede Zeile als eigene Datei transkribieren
(Test 2.12.: eine Gesamtdatei verliert Wörter am Zeilenanfang -> Fehlalarme), Wort-für-Wort-Vergleich.

Aufruf:
  python3 tools/verify_lines.py LINES.json AUDIO_DIR [--lang de] [--out report.md]

LINES.json: {"s2dB": "Das bedeutet: ...", "s3a": "..."}   (Datei AUDIO_DIR/<id>.mp3 oder de08_<id>.mp3)
Tags wie [warmly] werden ignoriert. Zeilen mit arabischer Schrift werden abgelehnt:
Arabisches (Isti'adha usw.) kommt NUR aus assets/fixed_clips, nie aus TTS in einer DE-Zeile.

Ergebnis je Zeile: OK (alle Wörter gleich) oder PRUEFEN mit der Liste der Unterschiede.
PRUEFEN heißt NICHT automatisch Fehler: Rechtschreibvarianten (Kaba/Kaaba) stehen in SAME.
Eine Zeile ist erst fertig, wenn sie OK ist oder jeder Unterschied begründet ist.
"""
import argparse, difflib, json, os, re, subprocess, sys, unicodedata
import numpy as np

SR = 16000
# Nur reine Schreibvarianten; KEINE Namen gleichsetzen, die anders klingen (Ismail/Ismael bleibt Fehler).
SAME = {"kaba": "kaaba", "oh": "o", "umrah": "umra", "das": "dass", "wahrgemacht": "wahr gemacht", "hinaufkam": "hinauf kam",
        "scharte": "scharrte"}

ARABIC = re.compile(r"[؀-ۿ]")


def norm_words(t):
    t = re.sub(r"\[[^\]]*\]", " ", t)
    t = unicodedata.normalize("NFC", t).lower()
    t = t.replace("ß", "ss").replace("–", " ").replace("-", " ")
    t = re.sub(r"[^\w\s]", " ", t)
    ws = []
    for w in t.split():
        v = SAME.get(w, w)
        if v:
            ws.extend(v.split())
    return ws


def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def find(audio_dir, lid):
    for n in (f"{lid}.mp3", f"de08_{lid}.mp3"):
        p = os.path.join(audio_dir, n)
        if os.path.exists(p):
            return p
    for n in sorted(os.listdir(audio_dir)):
        if n.endswith(f"_{lid}.mp3"):
            return os.path.join(audio_dir, n)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lines")
    ap.add_argument("audio_dir")
    ap.add_argument("--lang", default="de")
    ap.add_argument("--model", default="large-v3")
    ap.add_argument("--out")
    a = ap.parse_args()
    lines = json.load(open(a.lines, encoding="utf-8"))

    bad = [k for k, v in lines.items() if ARABIC.search(v)]
    if bad:
        sys.exit(f"STOP: arabische Schrift in TTS-Zeilen {bad} -> Arabisches aus assets/fixed_clips schneiden.")

    from faster_whisper import WhisperModel
    m = WhisperModel(a.model, device="cpu", compute_type="int8")
    heard = {}
    for lid in lines:
        p = find(a.audio_dir, lid)
        if not p:
            sys.exit(f"STOP: Datei fehlt für {lid}")
        segs, _ = m.transcribe(load(p), language=a.lang, beam_size=5, condition_on_previous_text=False)
        heard[lid] = [s.text for s in segs]
        print(lid, "|", " ".join(heard[lid]).strip(), flush=True)

    rep, n_ok = [], 0
    for lid, soll in lines.items():
        a_w, b_w = norm_words(soll), norm_words(" ".join(heard[lid]))
        diffs = []
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a_w, b_w, autojunk=False).get_opcodes():
            if op != "equal":
                diffs.append(f"{' '.join(a_w[i1:i2]) or '∅'} → {' '.join(b_w[j1:j2]) or '∅'}")
        ok = not diffs
        n_ok += ok
        rep.append(f"| {lid} | {'✅ OK' if ok else '⚠️ PRUEFEN'} | {'; '.join(diffs)} | {' '.join(heard[lid]).strip()} |")
    head = [f"# verify_lines {a.model} – {n_ok}/{len(lines)} OK", "", "| Zeile | Ergebnis | Unterschiede (Soll → gehört) | gehört |", "|---|---|---|---|"]
    out = "\n".join(head + rep) + "\n"
    print(out)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(out)


if __name__ == "__main__":
    main()
