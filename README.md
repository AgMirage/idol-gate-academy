# Idol Gate Academy companion site

Static site for GitHub Pages. Data-driven: all songs, cast and endings come from `data-src/`, built into `data/*.json`.

## Add a song
1. Copy the mp3 to `audio/<id>.mp3` (id = title in lowercase-with-dashes).
2. Lyrics: `python3 tools/extract_lyrics.py "<Batch N.md>" "<Title>" > data-src/lyrics/<id>.txt`
   (remove any line the recording skips).
3. Add an entry to `data-src/songs.json` in story order (id, title, singer, to, genre, art, voice, secret, feel).
   Spares: add `"spare": true` (they show behind the "Show spares" checkbox).
   `art` = an image slug in `img/` (e.g. `sloane-stage`). Optional `"video": "<slug>"` for `video/<slug>.mp4`.
4. Optional synced timing: `data-src/timing/<id>.json` = one `{t,e,w,we}` per sung line.
5. `python3 tools/build.py`, bump `?v=` on css/js in index.html if those changed, push.

## Add art
`python3 make_images.py <Mac Images folder> <site>` (in project files site-tools) makes `img/<slug>.jpg` + `img/th/<slug>.jpg`.

## Endings
`data-src/endings.json`: `[{"name": "...", "rarity": "SSR|SR|", "scenario": "F-Rank Debut"}]` (names only, locked cards).

## Synced lyric timing

Word timings come from Whisper (faster-whisper large-v3 on a demucs vocal stem), run on the Mac.
Each mp3 gets a `<name>.json` with `{"duration": s, "words": [[start, end, "word"], ...]}`.
Then: `python3 tools/align.py <song-id> <whisper.json>` writes `data-src/timing/<song-id>.json`
and prints any lines Whisper didn't hear. Rebuild with `python3 tools/build.py`.
If the recording skips a lyric line, delete it from `data-src/lyrics/<id>.txt` before aligning.
