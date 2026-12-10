"""Split a classic CNGOF RPC text (JNGOF 'texte court', 2013-2020) into tagged sentences.

Usage: python -I parse_cngof_rpc_classic.py <raw_txt (pdftotext -enc UTF-8 -raw)> <out_json>

In these documents every recommendation is a sentence that ends with its grade between brackets: '(grade A)', '(grade B)',
'(grade C)' or '(accord professionnel)'; statements of evidence carry a level of evidence '(NP1)'...'(NP4)'. A sentence
may carry several tags (one per clause). The parser keeps the body text (from the first numbered section to the
bibliography; the abstract 'Résumé' only repeats it), removes page furniture (page numbers, running heads), re-joins
lines, splits into sentences and keeps every sentence carrying at least one tag, with its numbered section heading.
Nothing is rewritten: the text is the PDF text with line breaks removed.
"""
import json, re, sys
from collections import Counter

raw_path, out_path = sys.argv[1:3]
raw = open(raw_path, encoding="utf-8").read()
pages = raw.split("\f")
HEAD = re.compile(r"^((?:[IVX]{1,5}|\d{1,2})(?:\.\d{1,2})*)\.?\s+([A-ZÉÈÊÀÂÎÔÛÇŒ0-9’'«»,()/:&+\- ]{4,})$")
TAG = re.compile(r"\((?:[^()]*?;\s*)?(grade\s+[ABC]|accord\s+professionnel|AP|NP\s?[1-4])(?:\s*[;,][^()]*)?\)", re.I)


def upper_ratio(s):
    letters = [c for c in s if c.isalpha()]
    return sum(c.isupper() for c in letters) / len(letters) if letters else 0


# running heads = short lines repeated on several pages
cnt = Counter(l.strip() for p in pages for l in set(p.splitlines()) if l.strip())
furniture = {l for l, n in cnt.items() if n >= 3 and len(l) < 60 and (upper_ratio(l) > 0.7 or l.isdigit())}

lines = []  # (page, text)
for pno, p in enumerate(pages, 1):
    for l in p.splitlines():
        t = l.strip()
        if not t or t in furniture or re.fullmatch(r"\d{1,4}", t):
            continue
        lines.append((pno, t))

start = next(i for i, (_, t) in enumerate(lines) if HEAD.match(t) and upper_ratio(t) > 0.8 and re.match(r"^(1|I)\.?\s", t))
end = next((i for i, (_, t) in enumerate(lines) if i > start and re.fullmatch(r"(Bibliographie|Références|RÉFÉRENCES|BIBLIOGRAPHIE)", t)), len(lines))
body = lines[start:end]

# tables and figures: their caption ('Tableau 1 - ...', 'Figure 1 - ...') is printed below them; the lines of the same page
# back to the last line that ends a sentence, and the caption (with its lower-case continuation lines), are removed from
# the running text (tables are extracted separately by extract_cngof_tables.py, figures are not transcribed)
CAP = re.compile(r"^(Tableau|Figure) ([0-9IVX]+) ?[-–:.]")
drop, captions = set(), []
for i, (pno, t) in enumerate(body):
    if CAP.match(t):
        j = i - 1
        while j >= 0 and body[j][0] == pno:
            note = any(re.match(r"^([a-h] [A-ZÉÀ]|[A-Z]{2,5} : )", body[x][1]) for x in range(max(0, j - 6), j + 1) if body[x][0] == pno)
            if re.search(r"[.:;?]$", body[j][1]) and not note:
                break  # end of a sentence of the running text (a table footnote 'a ...' is still part of the table)
            if not note and len(body[j][1]) >= 64 and len(body[j][1].split()) >= 9:
                break  # full-width line of running text interrupted by the table (the sentence continues after it)
            drop.add(j)
            j -= 1
        k = i
        drop.add(k)
        cap = t
        while k + 1 < len(body) and body[k + 1][0] == pno and (body[k + 1][1][:1].islower() or re.match(r"^\d+ ?: ", body[k + 1][1])):
            k += 1
            drop.add(k)
            cap += " " + body[k][1]
        captions.append({"page": pno, "caption": cap, "removed_lines": i - j - 1})
lost = [body[i] for i in sorted(drop) if TAG.search(body[i][1])]
body = [x for i, x in enumerate(body) if i not in drop]

# hyphenation: a line ending with '-' is joined without the hyphen unless the hyphenated form exists inside a line
inner = set(re.findall(r"\b(\w+-\w+)\b", " ".join(t for _, t in body)))
segments, heading, buf = [], None, []  # segments: (heading, [(page, text)])


def flush():
    global buf
    if buf:
        segments.append((heading, buf))
    buf = []


i = 0
while i < len(body):
    pno, t = body[i]
    if HEAD.match(t) and upper_ratio(t) > 0.8:
        h = t
        while i + 1 < len(body) and upper_ratio(body[i + 1][1]) > 0.8 and len(body[i + 1][1]) < 80 and not HEAD.match(body[i + 1][1]):
            i += 1
            h += " " + body[i][1]
        flush()
        heading = h
        i += 1
        continue
    buf.append((pno, t))
    i += 1
flush()

ABBR = re.compile(r"(?:(?:cf|p|pp|vs|ex|al|etc|coll|env|n°|fig|tab|Dr|Pr|M|Mme|réf)|[A-Z])\.$")


class _M:
    def __init__(self, text, a, b):
        self._t, self.a, self.b = text, a, b

    def group(self, _):
        return self._t[self.a:self.b]

    def start(self):
        return self.a

    def end(self):
        return self.b


def sentences(text):
    """split at '.', '!' or '?' outside brackets, followed by a space and an upper-case letter (or the end), not after
    an abbreviation (cf., p., vs., et al.)"""
    depth, a, opened = 0, 0, 0
    for i, c in enumerate(text):
        if c == "(":
            depth += 1
            opened = i
        elif depth and i - opened > 250:
            depth = 0  # bracket never closed in the source text
        elif c == ")":
            depth = max(0, depth - 1)
        elif c == "." and depth and text[i - 1] in ")]" and re.match(r"\s+[A-ZÉÈÀÂÎÔÇ«]", text[i + 1:i + 4]):
            depth = 0  # '... (NP2) [40]. En tant que' : a bracket left open in the source ends with the sentence
            yield _M(text, a, i + 1)
            a = i + 1
        elif c in ".!?" and depth == 0:
            nxt = text[i + 1:i + 3]
            if (i + 1 == len(text) or re.match(r"\s+[A-ZÉÈÀÂÎÔÇ«(–-]", text[i + 1:i + 4]) or re.match(r"\s+\d{1,2}\.\s+[A-ZÉÈÀ]", text[i + 1:i + 8]))                     and not ABBR.search(text[a:i + 1]) and not re.search(r"(^|\s)\d{1,2}\.$", text[a:i + 1]):
                yield _M(text, a, i + 1)
                a = i + 1
    if a < len(text):
        yield _M(text, a, len(text))


out = []
for heading, seg in segments:
    text, marks = "", []  # marks: char offset -> page
    for pno, t in seg:
        if text.endswith(" -") and t[:1].islower():
            text = text[:-2]  # 'nor -' + 'maux' (hyphenation printed with a space)
        elif text.endswith("-"):
            m = re.search(r"(\w+)-$", text)
            n = re.match(r"(\w+)", t)
            if m and n and f"{m.group(1)}-{n.group(1)}" in inner:
                pass
            elif n and t[0].islower():
                text = text[:-1]
        elif text:
            text += " "
        marks.append((len(text), pno))
        text += t
    # sentences: split after '.', '!' or '?' followed by a space and an upper-case letter (keeps '39 SA (grade C).' together)
    prev = None
    for m in sentences(text):
        s = m.group(0).strip()
        if not s:
            continue
        tags = [x.group(1) for x in TAG.finditer(s)]
        before, prev = prev, s
        if not tags:
            continue
        pg = sorted({p for off, p in marks if m.start() - 300 <= off <= m.end()} or {marks[0][1]})
        first = max((p for off, p in marks if off <= m.start()), default=marks[0][1])
        last = max((p for off, p in marks if off <= m.end()), default=first)
        out.append({"heading": heading, "text": s, "tags": tags, "pages": sorted({first, last}), "previous_sentence": before})
body_tags = len(TAG.findall(" ".join(t for _, t in body)))
got_tags = sum(len(o["tags"]) for o in out)
json.dump({"captions": captions, "tagged_lines_removed_with_tables": lost, "body_tag_count": body_tags, "captured_tag_count": got_tags, "furniture": sorted(furniture), "body_lines": [start, end], "sentences": out}, open(out_path, "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
c = Counter()
for o in out:
    kinds = {re.sub(r"\s+", " ", t.lower()).replace("np ", "np") for t in o["tags"]}
    c["reco" if any(k.startswith(("grade", "accord")) or k == "ap" for k in kinds) else "np_only"] += 1
print("ALERTE lignes taguées retirées:", len(lost)) if lost else None
print(len(out), "phrases", f"tags {got_tags}/{body_tags}", dict(c), "| sections", len({o["heading"] for o in out}))
