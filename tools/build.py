"""Build data/site.json + data/spares.json from data-src/.
  data-src/songs.json   song list in story order (spares have "spare": true)
  data-src/lyrics/<id>.txt   lyrics with [Section - notes] tags
  data-src/timing/<id>.json  optional word timings: [{"t","e","w","we"} per sung line] -> song becomes "synced"
  data-src/cast.json, data-src/endings.json
Run: python3 tools/build.py"""
import json, os, re
R = os.path.join(os.path.dirname(__file__), '..')
P = lambda *a: os.path.join(R, *a)
def lyric_lines(sid):
    f = P('data-src', 'lyrics', sid + '.txt')
    if not os.path.exists(f): return []
    out = []
    for raw in open(f, encoding='utf-8'):
        l = raw.strip()
        if not l: continue
        m = re.fullmatch(r'\[(.+?)\]', l)
        if m:
            tag = re.split(r'\s+-\s+', m.group(1))[0].strip()
            if tag.lower() in ('silence', 'riff'): continue
            out.append({'tag': tag})
        else:
            out.append({'l': l})
    return out
def build():
    songs = json.load(open(P('data-src', 'songs.json'), encoding='utf-8'))
    for s in songs:
        s['lines'] = lyric_lines(s['id'])
        tf = P('data-src', 'timing', s['id'] + '.json')
        s['synced'] = False
        if os.path.exists(tf):
            tm = json.load(open(tf)); sung = [l for l in s['lines'] if 'l' in l]
            if len(tm) == len(sung):
                for l, t in zip(sung, tm): l.update({k: v for k, v in t.items() if k in ('t', 'e', 'w', 'we', 'skip', 'ov')})
                s['synced'] = True
            else: print('timing mismatch for', s['id'], len(tm), len(sung))
        if not os.path.exists(P('audio', s['id'] + '.mp3')): print('MISSING audio', s['id'])
    cast = json.load(open(P('data-src', 'cast.json'), encoding='utf-8'))
    ends = json.load(open(P('data-src', 'endings.json'), encoding='utf-8')) if os.path.exists(P('data-src', 'endings.json')) else []
    main = [s for s in songs if not s.get('spare')]; sp = [s for s in songs if s.get('spare')]
    json.dump({'songs': main, 'cast': cast, 'endings': ends}, open(P('data', 'site.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'songs': sp}, open(P('data', 'spares.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(main), 'songs,', len(sp), 'spares,', len(cast), 'cast,', len(ends), 'endings')
build()
