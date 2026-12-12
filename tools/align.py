"""Align lyric lines to Whisper word timings.
Usage: python3 tools/align.py <id> <whisper.json>   -> writes data-src/timing/<id>.json and prints a report.
Whisper JSON: {"duration": s, "words": [[start, end, "word"], ...]}"""
import json, re, sys, os, difflib
R = os.path.join(os.path.dirname(__file__), '..')
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower().replace("'", ""))
def lyric_words(sid):
    lines = []
    for raw in open(os.path.join(R, 'data-src', 'lyrics', sid + '.txt'), encoding='utf-8'):
        l = raw.strip()
        if l and not re.fullmatch(r'\[.+\]', l): lines.append(l.split())
    return lines
def align(sid, wpath):
    W = json.load(open(wpath))['words']
    lines = lyric_words(sid)
    flat = [(i, j, norm(w)) for i, ln in enumerate(lines) for j, w in enumerate(ln)]
    a = [x[2] for x in flat]; b = [norm(w[2]) for w in W]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    t = [None] * len(a); e = [None] * len(a)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            for k in range(i2 - i1): t[i1 + k], e[i1 + k] = W[j1 + k][0], W[j1 + k][1]
        elif op == 'replace' and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1): t[i1 + k], e[i1 + k] = W[j1 + k][0], W[j1 + k][1]
        elif op == 'replace':  # spread the lyric words over the heard span
            s, f = W[j1][0], W[j2 - 1][1]; n = i2 - i1
            for k in range(n): t[i1 + k] = s + (f - s) * k / n; e[i1 + k] = s + (f - s) * (k + 1) / n
    # fill gaps by interpolation between known neighbours, within a line only
    out = []; report = []
    for i, ln in enumerate(lines):
        idx = [k for k, x in enumerate(flat) if x[0] == i]
        known = [k for k in idx if t[k] is not None]
        if not known:
            report.append(f'  UNHEARD: {" ".join(ln)}'); out.append(None); continue
        for k in idx:
            if t[k] is None:
                prev = max([q for q in known if q < k], default=None); nxt = min([q for q in known if q > k], default=None)
                if prev is not None and nxt is not None:
                    span = (t[nxt] - e[prev]) / (nxt - prev); t[k] = e[prev] + span * (k - prev - 1); e[k] = t[k] + span
                elif prev is not None: t[k] = e[prev] + .25 * (k - prev - 1); e[k] = t[k] + .25
                else: t[k] = t[nxt] - .25 * (nxt - k); e[k] = t[k] + .25
        ws = [round(t[k], 2) for k in idx]; we = [round(max(e[k], t[k] + .05), 2) for k in idx]
        out.append({'t': ws[0], 'e': we[-1], 'w': ws, 'we': we})
    # unheard lines: place between neighbours (still sung, just quiet)
    for i, o in enumerate(out):
        if o is None:
            p = next((out[q] for q in range(i - 1, -1, -1) if out[q]), None); n = next((out[q] for q in range(i + 1, len(out)) if out[q]), None)
            s = p['e'] if p else max(0, (n['t'] if n else 0) - 3); f = n['t'] if n else s + 3
            if f - s > 6: s, f = f - 3, f
            k = len(lines[i]); step = max(.15, (f - s) / max(k, 1))
            ws = [round(s + step * q, 2) for q in range(k)]; out[i] = {'t': ws[0], 'e': round(s + step * k, 2), 'w': ws, 'we': [round(x + step, 2) for x in ws]}
    matched = sum(1 for x in t if x is not None)
    print(f'{sid}: {matched}/{len(a)} lyric words placed, ratio {sm.ratio():.2f}'); print('\n'.join(report))
    json.dump(out, open(os.path.join(R, 'data-src', 'timing', sid + '.json'), 'w'))
if __name__ == '__main__': align(sys.argv[1], sys.argv[2])
