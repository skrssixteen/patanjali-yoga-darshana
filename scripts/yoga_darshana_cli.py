#!/usr/bin/env python3
"""
Patanjali Yoga Darshana CLI (पातञ्जलयोगदर्शनम्)
Curated & Presented by Shubham Kumar Singh, Assistant Professor,
Department of Science & Humanities, S-VYASA Deemed to be University.
Explore all 195 classical Yoga Sutras across 4 Padas in 9 Indian scripts and 32 languages.
"""
import argparse
import json
import os
import random
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

SCRIPT_OFFSETS = {
    "devanagari": 0x0900, "bengali": 0x0980, "gurmukhi": 0x0A00, "gujarati": 0x0A80,
    "odia": 0x0B00, "tamil": 0x0B80, "telugu": 0x0C00, "kannada": 0x0C80, "malayalam": 0x0D00,
}
TAMIL_MAP = {
    'अ':'அ','आ':'ஆ','इ':'இ','ई':'ஈ','उ':'உ','ऊ':'ஊ','ऋ':'ரு','ए':'ஏ','ऐ':'ஐ','ओ':'ஓ','औ':'ஔ',
    'ा':'ா','ि':'ி','ी':'ீ','ु':'ு','ू':'ூ','ृ':'்ரு','े':'ே','ै':'ை','ो':'ோ','ौ':'ௌ','्':'்',
    'ं':'ம்','ँ':'ம்','ः':'꞉','ॐ':'ஓம்',
    'क':'க','ख':'க','ग':'க','घ':'க','ङ':'ங','च':'ச','छ':'ச','ज':'ஜ','झ':'ஜ','ञ':'ஞ',
    'ट':'ட','ठ':'ட','ड':'ட','ढ':'ட','ण':'ண','त':'த','थ':'த','द':'த','ध':'த','न':'ந',
    'प':'ப','फ':'ப','ब':'ப','भ':'ப','म':'ம','य':'ய','र':'ர','ल':'ல','व':'வ','श':'ஶ','ष':'ஷ','स':'ஸ','ह':'ஹ','ळ':'ள',
    '०':'௦','१':'௧','२':'௨','३':'௩','४':'௪','५':'௫','६':'௬','७':'௭','८':'௮','९':'௯'
}


def transliterate(text, script):
    if script == "devanagari" or script not in SCRIPT_OFFSETS:
        return text
    if script == "tamil":
        return "".join(TAMIL_MAP.get(ch, ch) for ch in text)
    offset = SCRIPT_OFFSETS[script] - 0x0900
    return "".join(chr(ord(c) + offset) if (0x0901 <= ord(c) <= 0x0963 or 0x0966 <= ord(c) <= 0x096F) else c for c in text)


def load_sutras():
    with open(os.path.join(DATA_DIR, "yoga_sutras.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def main():
    p = argparse.ArgumentParser(description="Patanjali Yoga Darshana CLI (195 Yoga Sutras across 4 Padas).")
    sub = p.add_subparsers(dest="cmd")

    pr = sub.add_parser("read", help="Read a sutra by reference, e.g. read 1.2")
    pr.add_argument("ref", help="Sutra reference (e.g. 1.1, 1.2, 2.29, 2.46, 3.1, 4.34)")
    pr.add_argument("--script", default="devanagari", choices=list(SCRIPT_OFFSETS.keys()))

    ps = sub.add_parser("search", help="Search across all 195 Yoga Sutras")
    ps.add_argument("query")
    ps.add_argument("-n", "--limit", type=int, default=8)

    sub.add_parser("random", help="Display a random Yoga Sutra")

    pc = sub.add_parser("crux", help="Display the 32-language Crux of Patanjali Yoga Darshana")
    pc.add_argument("--lang", default="en")

    args = p.parse_args()
    if args.cmd == "read":
        data = load_sutras()
        for sec in data["sections"]:
            for m in sec["m"]:
                if m[0].lower() == args.ref.lower():
                    print(f"\n=== {sec['title']} ({sec['sa']}) · YS {m[0]} ===\n")
                    print(transliterate(m[1], args.script))
                    print(f"\nIAST:\n{m[2]}")
                    print(f"\nEN: {m[3]}\n")
                    return
        sys.exit(f"Sutra '{args.ref}' not found.")
    elif args.cmd == "search":
        data = load_sutras()
        q = args.query.lower()
        hits = []
        for sec in data["sections"]:
            for m in sec["m"]:
                if any(q in str(f).lower() for f in m):
                    hits.append((sec["title"], m))
                    if len(hits) >= args.limit:
                        break
            if len(hits) >= args.limit:
                break
        print(f"Showing {len(hits)} matches for '{args.query}':")
        for title, m in hits:
            print(f"\n--- {title} · YS {m[0]} ---\n{m[1]}\n{m[2]}\nEN: {m[3]}")
    elif args.cmd == "random":
        data = load_sutras()
        sec = random.choice(data["sections"])
        m = random.choice(sec["m"])
        print(f"\n=== {sec['title']} ({sec['sa']}) · YS {m[0]} ===\n{m[1]}\n\n{m[2]}\n\nEN: {m[3]}\n")
    elif args.cmd == "crux":
        cx = json.load(open(os.path.join(DATA_DIR, "crux_all.json"), encoding="utf-8"))
        lang = next((l for l in cx["languages"] if l["code"].lower() == args.lang.lower()), cx["languages"][0])
        print(f"\n=== {cx['title']} [{lang['name']} / {lang['native']}] ===")
        print(f"Essence: {lang['essence']}\n")
        for pd in cx["padas"]:
            print(f"• Pada {pd['num']} — {pd['title']} ({pd['count']} sutras): {pd['crux']}")
    else:
        p.print_help()


if __name__ == "__main__":
    main()
