# BoA – Produktion (Stand 2.12.2026)

Beloved of Allah Kids / أحباب الله. **Null Fehler vor Tempo.** Regeln: Notion «🚦 نقطة البداية» (oben: schnelle Null-Fehler-Pipeline).

⚠️ Keine Standbilder, kein Zoom/2.5D – nur echt animierte Clips. Das alte Bild+Kamerafahrt-Montage-System ist archiviert.

## Aktuell benutzt

| Was | Wo |
|---|---|
| Arabischer Ton 1–25 (Null-Fehler, geprüft) | `assets/ar_nullfehler/<folge>/` (+ `husary/`) |
| Deutscher Ton (Null-Fehler) | `assets/de_nullfehler/<folge>/` – fertig: 01, 02, 03, 08, 14, 15, 16, 17, 18 |
| Feste Oma-Clips (nie neu generieren) | `assets/fixed_clips/de/` (Isti'adha, «Allah, der Erhabene, sagt:», «Iljas und Noah schlafen schon.») |
| Familien-Clips / Episoden-Clips (Vidu) | `assets/familie_clips/`, `assets/clips/<folge>/` |
| Prüfung DE/AR-Ton | `tools/verify_lines.py` (whisper large-v3, jede Datei einzeln) · Workflow `whisper_check` → `reviews/whisper/<folge>/` |
| Mund-Prüfung Clips | `tools/mouth_sync_check.py` |
| Qur'an-Verse holen | `tools/fetch_verses.py` · Workflow `verses` |
| Charakter-Referenzen | `out/char_refs/`, `out/folge16_dhulkifl_imgcheck/` (noah_full, ilyas_full, master_A_buch_full …) |
| Montage / Untertitel / Shorts / Thumbnails | `tools/ep_build.py` (Workflow `ep`), `subs`, `shorts`, `short_tts`, `thumb_i18n.py`, `tv_compilation.py` |

## Archiv

`_archiv/` = alte Einmal-Werkzeuge und Workflows (Nuh/Musa-Fixes, Stimmtests, edge-tts-Gratis-Dub, 2.5D-Parallax-Montage).
Nicht mehr benutzen. Workflows dort laufen nicht. Bei Bedarf zurückschieben.

## Regeln

- Kein Upload zu YouTube ohne Prüfung und Freigabe des Besitzers («ارفع»).
- Jede neue Datei mit Quelle (ElevenLabs-Knoten/Generation oder Schnitt-Sekunden) im README des Ordners.
