#!/usr/bin/env python3

"""
Reads lines from stdin (each line is a clipboard text change) and prints lookup
results for detected Japanese words.
"""

import re
import shutil
import subprocess
import sqlite3
from typing import List, Tuple

JAP_REGEX = re.compile(r'[\u3040-\u30FF\u4E00-\u9FFF]') # Hiragana, katakana, and kanji.

def is_japanese(s: str) -> bool:
    return bool(JAP_REGEX.search(s))

def tokenize(text: str) -> Tuple[List[str], bool]:
    try:
        # pip install "fugashi[unidic-lite])"
        from fugashi import Tagger
        tagger = Tagger()
        return ([word.surface for word in tagger(text)], True)
    except Exception:
        # Naive longest-match sliding window of substrings (works for short phrases).
        tokens = set()
        n = len(text)
        for i in range(n):
            for j in range(i+1, min(n, i+20)+1):
                piece = text[i:j]
                # Require at least one CJK char.
                if JAP_REGEX.search(piece): tokens.add(piece)
        # Sort by length desc so longer matches are returned first.
        return (sorted(tokens, key=len, reverse=True), False)

def lookup(db: sqlite3.Connection, token: str, limit=3) -> List[Tuple[str,str,str]]:
    cur = db.execute("""
        SELECT token, reading, gloss FROM entries
        WHERE token = ? COLLATE NOCASE
        LIMIT ?
    """, (token, limit))
    return cur.fetchall()

def lookup_like(db: sqlite3.Connection, token: str, limit=5) -> List[Tuple[str,str,str]]:
    cur = db.execute("""
        SELECT token, reading, gloss FROM entries
        WHERE token LIKE ? ESCAPE '\\'
        LIMIT ?
    """, (f"%{token}%", limit))
    return cur.fetchall()

def process_clipboard_line(db: sqlite3.Connection, notify: int, line: str):
    line = line.strip()
    if not line: return
    if not is_japanese(line): return
    tokens, has_fugashi = tokenize(line)
    printed = set()
    s = []
    for i, t in enumerate(tokens):
        s.append(f"=== {i+1}: {t}")
        if t in printed: continue
        rows = lookup(db, t)
        if not rows: rows = lookup_like(db, t)
        if not rows: continue
        for tok, reading, gloss in rows:
            # Skip if token is a single kana character.
            if len(tok) == 1 and re.fullmatch(r'[\u3040-\u30FF]', tok):
                continue
            s.append(f"  {tok} [{reading}] — {gloss}")
        printed.add(t)
    if not printed:
        s += "[no results]"

    lines_str = "\n".join(s)
    fugashi_text = "" if has_fugashi else "(no fugashi)\n"
    print(f"\n{fugashi_text}{lines_str}")

    if notify >= 0 and shutil.which("notify-send"):
        cmd = [ "notify-send" ]
        if notify > 0:
            cmd.extend(["-t", str(1000 * notify)])
        cmd.append(lines_str)
        subprocess.run(cmd)

def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('db', help='Path to import_jmdict.py output file')
    p.add_argument("--notify", type=int, default=-1, help="Show notifications with notify-send for this many seconds (-1 to disable, 0 for indefinite display)")
    args = p.parse_args()

    db = sqlite3.connect(args.db)
    try:
        import sys
        for line in sys.stdin:
            process_clipboard_line(db, args.notify, line)
    except KeyboardInterrupt:
        print('\nStopped.')

if __name__ == '__main__':
    main()
