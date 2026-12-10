"""Recommendations of CNGOF articles in GOFS (Elsevier) and of the HAS-format RPC, from pdf_text_gofs.py text.

Usage: python -I parse_cngof_gofs.py <gofs_txt> <out_json> <mode: boxed|sentences>

boxed (GRADE articles: Examen pelvien 2023, Mort fœtale 2024): in the body each recommendation is printed as
  'Recommandation 2.1.3 – <text>' followed by a box of capital lines: 'RECOMMANDATION FORTE' / 'RECOMMANDATION FAIBLE' /
  'ABSENCE DE RECOMMANDATION' / 'PAS DE RECOMMANDATION' / 'ACCORD PROFESSIONNEL' / 'AVIS D'EXPERTS', then
  'QUALITÉ DE LA PREUVE <level>'. The clinical question ('Q2.1.3 – ... ?') precedes it. The abstract (summary with the
  grades in brackets) is not used: the body is the reference.
sentences (Ménopause 2021, HAS imagerie de l'endométriose 2025): every recommendation is a sentence ending with its
  grade in brackets: '(grade A/B/C)', '(avis d'expert)', '(accord d'experts)', '(accord professionnel)', '(AE)';
  statements of evidence carry '(NP1)'...'(NP4)'.
Page furniture (running heads, page numbers, journal line, HAS running head) is removed; nothing is rewritten.
"""
import json, re, sys
from collections import Counter

src, out_path, mode = sys.argv[1:4]
pages = open(src, encoding="utf-8").read().split("\f")
# running heads: lines repeated on 3 pages or more among the first / last 4 lines of the page
edge = lambda p: [l.strip() for l in p.splitlines() if l.strip()][:4] + [l.strip() for l in p.splitlines() if l.strip()][-4:]
cnt = Counter(l for p in pages for l in set(edge(p)))
FURN = re.compile(r"^(Gynécologie Obstétrique Fertilité & Sénologie|G Model|GOFS-\d+|Disponible en ligne|https://doi\.org/|"
                  r"Pour citer cet article|.{0,80} et al\. Gynécologie Obstétrique|HAS • )")
AUTHORS = re.compile(r"^(?:[A-ZÉ]\.(?:-[A-ZÉ]\.)? [A-ZÉ][\w’'-]+(?: [A-ZÉ][\w’'-]+)?, ){1,3}[A-ZÉ]\.(?:-[A-ZÉ]\.)? [A-ZÉ][\w’'-]+(?: [A-ZÉ][\w’'-]+)? et al\.$")  # running head
furniture = {l for l, n in cnt.items() if n >= 3 and len(l) < 130 and not re.search(r"[.;:]$", l)
             and not re.match(r"^(RECOM|ABSENCE|PAS DE|ACCORD|AVIS|QUALIT|[Aa]vis d|[Aa]ccord d)", l)}


def clean(l):
    l = re.sub(r"^HAS • [^•]+ • \w+ \d{4} ?\d{0,3}", "", l).strip()  # HAS running head glued to the next words
    l = re.sub(r"^https://doi\.org/\S+?(?=[A-Z][a-z]?\.)", "", l).strip()
    return l


lines = []
for pno, p in enumerate(pages, 1):
    for l in p.splitlines():
        t = l.strip()
        if not t or t in furniture or FURN.match(t) or re.fullmatch(r"\d{1,3}", t) or AUTHORS.match(t):
            if t.startswith("HAS • "):
                t = clean(t)
                if t:
                    lines.append((pno, t))
            continue
        lines.append((pno, t))

HEAD = re.compile(r"^(\d{1,2}(?:\.\d{1,2}){0,4})\.?\s+([A-ZÉÈÀÂÎÔÇ][^.]{2,110})$")
BOX = re.compile(r"^(RECOMM?ANDATI?ON\s*:?\s*(FORTE|FAIBLE)|ABSENCE DE RECOMM?ANDATI?ON|PAS DE RECOMM?ANDATI?ON|ACCORD PROFESSIONNEL|"
                 r"AVIS D['’]EXPERTS?|[Aa]vis d['’]experts?|ACCORD D['’]EXPERTS?|[Aa]ccord d['’]experts?|QUALIT[ÉÈE] (DE )?(LA )?PREUVE [A-ZÉÈ ]+)\s*$")
UNIT = re.compile(r"^(Recommandation|Proposition|Avis d['’]experts?|Accord d['’]experts?)\s*(\d+(?:\.\d+)*)?\s*[–-]\s*(.*)$")
QUEST = re.compile(r"^(?:\d+(?:\.\d+)*\.\s+)?(Q(?:uestion\s*)?\d+(?:\.\d+)*)\.?\s*[–:-]?\s+([A-ZÉÈÀ].*)$")


def join(parts):
    text = ""
    for t in parts:
        if text.endswith("-") and t[:1].islower() and not re.search(r"\b(anti|non|post|pré|sous|auto|extra|intra|semi)-$", text):
            text = text[:-1] + t
        elif text:
            text += " " + t
        else:
            text = t
    return text


out = []
if mode == "boxed":
    end = next((i for i, (_, t) in enumerate(lines) if re.fullmatch(r"(Références|RÉFÉRENCES|Références bibliographiques)", t)), len(lines))
    first_unit = next(i for i, (_, t) in enumerate(lines) if UNIT.match(t) and len(UNIT.match(t).group(3)) > 20)
    heading, question = None, None
    i = first_unit
    # the heading in force at the first unit
    for j in range(first_unit, -1, -1):
        if HEAD.match(lines[j][1]):
            heading = lines[j][1]
            break
    while i < end:
        pno, t = lines[i]
        m, q = UNIT.match(t), QUEST.match(t)
        if HEAD.match(t) and not m and not q:
            heading = t
            i += 1
            continue
        if q:
            parts, k = [q.group(2)], i
            while not parts[-1].rstrip().endswith(("?", ")")) and k + 1 < end and not UNIT.match(lines[k + 1][1]) and k - i < 4:
                k += 1
                parts.append(lines[k][1])
            question = f"{q.group(1)} – " + join(parts)
            i = k + 1
            continue
        if m:
            parts, pgs, k = [m.group(3)], {pno}, i
            while k + 1 < end and not BOX.match(lines[k + 1][1]) and not UNIT.match(lines[k + 1][1]) and not QUEST.match(lines[k + 1][1]) \
                    and not lines[k + 1][1].startswith("Argumentaire"):
                k += 1
                parts.append(lines[k][1])
                pgs.add(lines[k][0])
            box = []
            while k + 1 < end and BOX.match(lines[k + 1][1]):
                k += 1
                box.append(lines[k][1])
                pgs.add(lines[k][0])
            out.append({"kind": m.group(1), "number": m.group(2), "heading": heading, "question": question,
                        "text": join(parts), "box": box, "pages": sorted(pgs)})
            i = k + 1
            continue
        i += 1
    print(len(out), "unités", Counter(" / ".join(o["box"][:1]) or "SANS ENCADRÉ" for o in out).most_common())
else:
    TAG = re.compile(r"\((?:[^()]*?;\s*)?(grade\s+[ABC]|avis\s+d['’]experts?|accord\s+d['’]experts?|accord\s+professionnel|AE|AP|NP\s?[1-4])"
                     r"(?:\s*[;,][^()]*)?\)", re.I)
    start = next((i for i, (_, t) in enumerate(lines) if re.match(r"^1\.\s+[A-ZÉ]", t)), 0)
    end = next((i for i, (_, t) in enumerate(lines) if i > start and re.fullmatch(r"(Références|RÉFÉRENCES|Bibliographie|Annexe 1\.?.*)", t)), len(lines))
    # unruled tables ('Tableau 2' + title + rows): the marker, the title and the rows (bullets '–', short labels) are
    # left out of the running text; they are listed in failed_extractions by the builder
    body, skip, tables = [], 0, []
    for pno, t in lines[start:end]:
        if re.match(r"^Fig\. \d+\. ", t):  # figure caption (1 to 3 lines, ends with a full stop)
            skip = 3 if not t.rstrip().endswith(".") else 0
            continue
        if skip == 3:
            if t.rstrip().endswith("."):
                skip = 0
            continue
        if re.fullmatch(r"Tableau \d+", t):
            skip = 2
            tables.append({"page": pno, "caption": t})
            continue
        if skip == 2:
            tables[-1]["caption"] += " - " + t
            skip = 1
            continue
        if skip == 1 and (t.startswith("–") or (len(t) < 50 and not re.search(r"[.;]$|\((grade|avis|accord|NP)", t, re.I))):
            continue
        skip = 0
        body.append((pno, t))
    heading, segs, buf = None, [], []
    for pno, t in body:
        if HEAD.match(t) and not TAG.search(t) and len(t) < 110:
            if buf:
                segs.append((heading, buf))
            heading, buf = t, []
            continue
        buf.append((pno, t))
    if buf:
        segs.append((heading, buf))
    ABBR = re.compile(r"(?:\b(?:cf|p|pp|vs|ex|al|etc|coll|env|n°|fig|tab|Dr|Pr|M|Mme|réf)|\b[A-Z])\.$")
    for heading, seg in segs:
        text, marks = "", []
        for pno, t in seg:
            sep = "" if (text.endswith("-") and t[:1].islower()) else (" " if text else "")
            if sep == "":
                text = text[:-1] if text.endswith("-") else text
            marks.append((len(text) + len(sep), pno))
            text += sep + t
        depth, a, prev, opened = 0, 0, None, 0
        spans = []
        for i, c in enumerate(text):
            if c == "(":
                depth += 1; opened = i
            elif depth and i - opened > 250:
                depth = 0
            elif c == ")":
                depth = max(0, depth - 1)
            elif c in ".!?" and depth == 0:
                nxt = text[i + 1:i + 24]
                if (i + 1 == len(text) or re.match(r"\s*\(?[A-ZÉÈÀÂÎÔÇ«–-]", nxt) and not re.match(r"\s*\((grade|avis|accord|AE|AP|NP)", nxt, re.I)) \
                        and not ABBR.search(text[a:i + 1]):
                    spans.append((a, i + 1)); a = i + 1
        spans.append((a, len(text)))
        # a tag printed just after the full stop ('... adjacentes.(Grade B).') belongs to the sentence before it
        for a, b in spans:
            s = text[a:b].strip()
            if not s:
                continue
            tags = [x.group(1) for x in TAG.finditer(s)]
            before, prev = prev, s
            if not tags:
                continue
            first = max((p for off, p in marks if off <= a), default=marks[0][1])
            last = max((p for off, p in marks if off <= b), default=first)
            out.append({"heading": heading, "text": s, "tags": tags, "pages": sorted({first, last}), "previous_sentence": before})
    print(len(out), "phrases taguées", Counter(re.sub(r"\s+", " ", t.lower()) for o in out for t in o["tags"]).most_common())
json.dump({"mode": mode, "furniture": sorted(furniture), "items": out, "unruled_tables": tables if mode != "boxed" else []}, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
