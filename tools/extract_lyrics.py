"""Pull the lyric block of one song out of a Gemini prompt file.
Usage: python3 tools/extract_lyrics.py "<prompts.md>" "<Song Title>" > data-src/lyrics/<id>.txt"""
import sys, re
md, title = sys.argv[1], sys.argv[2]
t = open(md, encoding='utf-8').read()
i = t.index('Title of song: ' + title)
block = t[i:t.index('```', i)]
lines = block.split('\n')
start = next(k for k, l in enumerate(lines) if l.startswith('['))
print('\n'.join(lines[start:]).strip())
