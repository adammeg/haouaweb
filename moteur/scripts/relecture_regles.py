"""Dossier de relecture des règles du moteur clinique (10/12/2026).

Usage : python scripts/relecture_regles.py [--out docs/clinical_engine/RELECTURE_REGLES_CRITIQUES_ELEVEES.md]
                                           [--severity critical,high] [--app <chemin de haouaweb>]

Une fiche par règle, classée par gravité puis par type et domaine : déclenchement en clair, seuils avec leur ancre mot pour
mot, messages (général et branches), sources citées (texte, cotation, page), posologies liées, cas de test embarqués,
notes et limites, données que le dossier de l'application peut fournir (si --app est donné), et points à vérifier
repérés automatiquement. Le document est en lecture seule pour le moteur : il ne modifie ni ne signe rien.
"""
import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KB = os.path.join(ROOT, "data", "clinical_kb", "updates_2025_2026")
ENG = os.path.join(ROOT, "data", "clinical_engine")

SEV = {"critical": "critique", "high": "élevée", "moderate": "modérée", "low": "faible"}
KIND = {"emergency": "urgence", "alert": "alerte", "recommendation": "recommandation", "information": "information",
        "diagnostic_criterion": "critère diagnostique"}
RES = {"met": "remplie", "not_met": "non remplie", "indeterminate": "indéterminée", "not_applicable": "non applicable",
       "possible": "possible (critère clinique à confirmer)"}
KIND_ORDER = ["emergency", "alert", "diagnostic_criterion", "recommendation", "information"]
OPS = {">=": "≥", ">": ">", "<=": "≤", "<": "<", "==": "=", "!=": "≠"}


def load_jsonl(name, key):
    out = {}
    for l in open(os.path.join(KB, name), encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            out[r[key]] = r
    return out


def args():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default=os.path.join(ROOT, "docs", "clinical_engine", "RELECTURE_REGLES_CRITIQUES_ELEVEES.md"))
    p.add_argument("--severity", default="critical,high")
    p.add_argument("--app", default=None, help="dépôt de l'application (haouaweb) pour la couverture par le dossier")
    return p.parse_args()


A = args()
RECS = load_jsonl("recommendations.jsonl", "recommendation_id")
CHUNKS = load_jsonl("clinical_chunks.jsonl", "chunk_id")
VARS = {v["id"]: v for v in json.load(open(os.path.join(ENG, "variables.json"), encoding="utf-8"))["variables"]}
DOSES = json.load(open(os.path.join(ENG, "dosing", "posologies.json"), encoding="utf-8"))["entries"]
RULES = []
for f in sorted(glob.glob(os.path.join(ENG, "rules", "*.json"))):
    for r in json.load(open(f, encoding="utf-8"))["rules"]:
        r["_file"] = os.path.basename(f)
        RULES.append(r)
AVIS_PATH = os.path.join(ROOT, "docs", "clinical_engine", "relecture_avis_expert.json")
_AV = json.load(open(AVIS_PATH, encoding="utf-8")) if os.path.exists(AVIS_PATH) else {}
AVIS, DECISION = _AV.get("avis", {}), _AV.get("decision")
ALL_MESSAGES = {}
for r in RULES:
    ALL_MESSAGES.setdefault(r["action"]["message"], []).append(r["rule_id"])

# Variables que le dossier de l'application peut fournir (adaptateur, signes d'urgence, saisie au poste) + dérivées.
FED = None
if A.app:
    src = ""
    for rel in ("src/lib/moteur/adaptateur.ts", "src/lib/workflow/signes-urgence.ts"):
        p = os.path.join(A.app, rel)
        if os.path.exists(p):
            src += open(p, encoding="utf-8").read()
    FED = set(re.findall(r'\bvar: "([a-z0-9_]+)"', src)) | set(re.findall(r'\{ id: "([a-z0-9_]+)", libelle', src))
    m = re.search(r"POSTE_VERS_MOTEUR[^{]*\{([^}]*)\}", src)
    if m:
        FED |= set(re.findall(r':\s*"([a-z0-9_]+)"', m.group(1)))
    FED = {v for v in FED if v in VARS}
    derived = {"age_years": {"birth_date"}, "bmi": {"weight_kg", "height_cm"}, "ga_weeks": {"ga_days"},
               "ga_completed_weeks": {"ga_days"}, "multiparous": {"parity"}, "pregnancy_trimester": {"ga_days"},
               "serum_hcg_change_48h_direction": {"serum_hcg"}, "serum_hcg_change_48h_magnitude_pct": {"serum_hcg"}}
    FED |= {d for d, base in derived.items() if base <= FED}


def label(var):
    v = VARS.get(var)
    return f"{v['label']} (`{var}`)" if v else f"`{var}` (variable inconnue)"


def leaf_text(n):
    op, var = n["op"], n["var"]
    if op == "is_true":
        return f"{label(var)} = oui"
    if op == "is_false":
        return f"{label(var)} = non"
    if op == "known":
        return f"{label(var)} renseigné(e)"
    if op == "in":
        return f"{label(var)} ∈ {{{', '.join(map(str, n['values']))}}}"
    if op == "between":
        return f"{label(var)} entre {n['min']} et {n['max']} {n.get('unit', '')}".rstrip()
    if op == "observed_within":
        return f"{label(var)} observé(e) depuis {n.get('days')} j au plus"
    if op in ("rising", "falling"):
        return f"{label(var)} {'en hausse' if op == 'rising' else 'en baisse'}"
    if "by_unit" in n:
        alts = " ou ".join(f"{OPS[op]} {s['value']} {u}" for u, s in n["by_unit"].items())
        return f"{label(var)} {alts} (selon l'unité saisie)"
    return f"{label(var)} {OPS.get(op, op)} {n.get('value')} {n.get('unit', '') or ''}".rstrip()


def cond(n, depth=0):
    """Condition en liste à puces indentées (Kleene : indéterminé si une donnée utile manque)."""
    pad = "  " * depth
    if n is None:
        return [pad + "- (aucune condition)"]
    if n.get("always"):
        return [pad + "- toujours"]
    if "all" in n:
        if len(n["all"]) == 1:
            return cond(n["all"][0], depth)
        return [pad + "- **toutes** les conditions suivantes :"] + [l for x in n["all"] for l in cond(x, depth + 1)]
    if "any" in n:
        if len(n["any"]) == 1:
            return cond(n["any"][0], depth)
        return [pad + "- **au moins une** des conditions suivantes :"] + [l for x in n["any"] for l in cond(x, depth + 1)]
    if "not" in n:
        return [pad + "- **PAS** :"] + cond(n["not"], depth + 1)
    return [pad + "- " + leaf_text(n)]


def leaves(n):
    if not isinstance(n, dict):
        return
    if "op" in n:
        yield n
    for k in ("all", "any"):
        for x in n.get(k, []):
            yield from leaves(x)
    if "not" in n:
        yield from leaves(n["not"])


def anchored(n):
    out = []
    for l in leaves(n):
        if "by_unit" in l:
            for u, s in l["by_unit"].items():
                out.append((l, OPS[l["op"]], s["value"], u, s["anchor"]))
        elif l.get("anchor"):
            if l["op"] == "between":
                out.append((l, "entre", f"{l['min']} et {l['max']}", l.get("unit", ""), l["anchor"]))
            else:
                out.append((l, OPS.get(l["op"], l["op"]), l.get("value"), l.get("unit", ""), l["anchor"]))
    return out


def source(ref):
    r = RECS.get(ref)
    if r:
        return dict(text=r["recommendation_text"], who=f"{r['source_society']}, {r['document_title']} ({(r.get('publication_date') or '')[:4]})",
                    page=r.get("source_page"), grade=r.get("recommendation_grade"), level=r.get("evidence_level"),
                    status=r.get("extraction_status"))
    c = CHUNKS.get(ref)
    if c:
        return dict(text=c["text"], who=f"{c['source_society']}, {c['document_title']} ({(c.get('publication_date') or '')[:4]})",
                    page=c.get("source_page"), grade=None, level=None, status=c.get("extraction_status"))
    return None


INCL = re.compile(r"≥|≤|=>|>=|<=|\bor (more|less|above|below|over|under|greater|higher|lower)\b|\bat (least|most)\b|\bou plus\b|\bou moins\b|\bau moins\b|\bau plus\b|ou égal|\bup to\b|\bmaximum\b|\bminimum\b", re.I)
STRICT = re.compile(r"(?<![≥≤])[<>](?!=)|\bmore than\b|\bgreater than\b|\babove\b|\bover\b|\bexceed\w*|\bless than\b|\bbelow\b|\bunder\b|\bfewer than\b|supérieur(e)?s? à|inférieur(e)?s? à|\bplus de\b|\bmoins de\b", re.I)
UP = re.compile(r"≥|>|\bmore\b|\bgreater\b|\babove\b|\bover\b|\bexceed\w*|\bat least\b|\bminimum\b|\bhigher\b|supérieur|\bplus\b|\bau moins\b", re.I)
DOWN = re.compile(r"≤|<|\bless\b|\bbelow\b|\bunder\b|\bfewer\b|\bat most\b|\bmaximum\b|\bup to\b|\blower\b|inférieur|\bmoins\b", re.I)


def threshold_check(op, val, anc):
    """Cohérence du sens et de l'inclusion entre l'opérateur de la règle et l'ancre. Une règle qui teste le complément
    du seuil de la source (« < 30 » face à « 30 or more ») est cohérente si l'inclusion est inversée."""
    if re.search(r"\b(maximum|minimum)\b", anc, re.I):
        return None                                   # limite à ne pas atteindre : « ≥ max » = limite atteinte, cohérent
    up, down = bool(UP.search(anc)), bool(DOWN.search(anc))
    if up == down:
        return None                                   # sens non lisible dans l'ancre : rien à dire
    incl = bool(INCL.search(anc))
    if not incl and not STRICT.search(anc):
        return None
    r_up, r_incl = op in ("≥", ">"), op in ("≥", "≤")
    same = r_up == up
    if same and r_incl != incl:
        return f"Seuil {'inclusif' if r_incl else 'strict'} ({op} {val}) alors que l'ancre est {'inclusive' if incl else 'stricte'} : « {anc} »."
    if not same and r_incl == incl:
        return (f"Complément du seuil de la source ({op} {val}) avec la même inclusion que l'ancre « {anc} » : "
                f"la valeur exactement au seuil est comptée des deux côtés ou d'aucun.")
    return None


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()


def flags(r):
    f = []
    gen = norm(r["action"]["message"])
    for b in r.get("action_branches") or []:
        bm = norm(b["message"])
        if bm == gen:
            continue                                   # message identique : le moteur ne l'affiche qu'une fois
        if gen and (gen in bm or bm in gen):
            f.append("Message de branche qui reprend le message général : redondance à l'affichage.")
    for l, op, val, unit, anc in anchored(r["applicability"]) + anchored(r["criteria"]) + \
            [x for b in r.get("action_branches") or [] for x in anchored(b["when"])]:
        if op in OPS.values():
            x = threshold_check(op, val, anc)
            if x:
                f.append(x)
    if r["kind"] == "emergency" and r["severity"] != "critical":
        f.append(f"Type « urgence » avec une gravité « {SEV[r['severity']]} » : cohérence à confirmer.")
    if r["severity"] == "critical" and r["kind"] in ("recommendation", "information"):
        f.append(f"Gravité critique pour une « {KIND[r['kind']]} » : cohérence à confirmer.")
    txt = " ".join(filter(None, [r.get("interpretation_notes"), r.get("limitations")]))
    for kw in ("À VALIDER", "à valider", "choix clinique", "convention", "non sourcé", "sans source"):
        if kw in txt:
            f.append(f"Les notes mentionnent « {kw} » : choix non tiré de la source, à confirmer.")
            break
    refs = list(dict.fromkeys(r["action"].get("quote_refs", []) + [q for b in r.get("action_branches") or [] for q in b.get("quote_refs", [])]))
    for q in refs:
        s = source(q)
        if s is None:
            f.append(f"Source citée introuvable dans la base : {q}.")
        elif s["status"] != "VERIFIED":
            f.append(f"Source citée au statut {s['status']} : {q}.")
    others = [x for x in ALL_MESSAGES.get(r["action"]["message"], []) if x != r["rule_id"]]
    if others:
        f.append("Même message général que : " + ", ".join(others) + ".")
    if FED is not None and r["kind"] in ("emergency", "alert") and r["severity"] == "critical":
        used = {l["var"] for l in leaves(r["criteria"])}
        if used and not used & FED:
            f.append("Urgence ou alerte critique qu'aucune donnée du dossier de l'application ne peut déclencher aujourd'hui.")
    return f


def coverage(r):
    if FED is None:
        return None
    used = set(r.get("required_variables", [])) | {l["var"] for l in leaves(r["applicability"])} | {l["var"] for l in leaves(r["criteria"])}
    miss = sorted(used - FED)
    state = "complète" if not miss else ("aucune" if len(miss) == len(used) else "partielle")
    return state, miss


def card(i, r):
    L = []
    L.append(f"### {i}. `{r['rule_id']}` — {r['title']}")
    L.append("")
    sig = f"signée le {r['reviewed_at']}" if r.get("status") == "validated" else f"**statut : {r.get('status')}**"
    L.append(f"{KIND[r['kind']].capitalize()} · gravité **{SEV[r['severity']]}** · priorité {r.get('priority')} · version {r['version']} · "
             f"{sig} · domaine {r['domain']} ({r.get('subdomain') or '—'}) · fichier `{r['_file']}`")
    L.append("")
    L.append("**S'applique si :**")
    L += cond(r["applicability"])
    L.append("")
    L.append("**Se déclenche si :**")
    L += cond(r["criteria"])
    L.append("")
    anc = anchored(r["applicability"]) + anchored(r["criteria"])
    br_anc = [x for b in r.get("action_branches") or [] for x in anchored(b["when"])]
    if anc or br_anc:
        L.append("**Seuils et ancrage mot pour mot dans la source :**")
        for l, op, val, unit, a in anc + br_anc:
            L.append(f"- `{l['var']}` {op} {val} {unit or ''} — « {a} »".replace("  ", " "))
        L.append("")
    L.append("**Message affiché :**")
    L.append(f"> {r['action']['message']}")
    for b in r.get("action_branches") or []:
        w = b["when"]
        head = "dans les autres cas" if w.get("always") else "si " + "; ".join(x.lstrip("- ").strip() for x in cond(w))
        L.append(f">")
        L.append(f"> *Branche ({head})* : {b['message']}")
    L.append("")
    refs = list(dict.fromkeys(r["action"].get("quote_refs", []) + [q for b in r.get("action_branches") or [] for q in b.get("quote_refs", [])]))
    roles = {e["ref"]: e.get("role") for e in r.get("evidence", [])}
    refs += [e["ref"] for e in r.get("evidence", []) if e["ref"] not in refs]
    L.append("**Sources citées :**")
    for q in refs:
        s = source(q)
        if not s:
            L.append(f"- `{q}` : **introuvable dans la base**")
            continue
        cot = " ; ".join(x for x in (s["grade"], s["level"]) if x)
        meta = ", ".join(x for x in (s["who"], s["page"], cot or None, roles.get(q)) if x)
        t = norm(s["text"])
        if len(t) > 700:
            t = t[:700] + " […]"
        L.append(f"- `{q}` ({meta}) : « {t} »")
    L.append("")
    doses = [d for d in DOSES if r["rule_id"] in d.get("rule_ids", [])]
    if doses:
        L.append("**Posologies citées (affichées seulement si la recommandation n'est pas suspendue) :**")
        for d in doses:
            L.append(f"- `{d['dose_id']}` ({d.get('status')}) : « {norm(d['quote'])} » ({d['source_ref']})")
        L.append("")
    for key, name in (("divergences", "Divergences entre sources"), ("interpretation_notes", "Notes d'interprétation"),
                      ("limitations", "Limites")):
        if r.get(key):
            L.append(f"**{name} :** {norm(r[key])}")
            L.append("")
    tests = r.get("tests", [])
    if tests:
        L.append("**Cas de test embarqués :** " + " ; ".join(f"{t['name']} → {RES.get(t['expect'], t['expect'])}" for t in tests))
        L.append("")
    cov = coverage(r)
    if cov:
        L.append(f"**Données depuis le dossier de l'application :** {cov[0]}" + (" (manquent : " + ", ".join(f"`{v}`" for v in cov[1]) + ")" if cov[1] else ""))
        L.append("")
    exp = {t["expect"] for t in tests}
    tech = []
    if "met" not in exp:
        tech.append("aucun cas « remplie »")
    if not exp & {"not_met", "not_applicable"}:
        tech.append("aucun cas « non remplie » ni « non applicable »")
    if tech:
        L.append("*Point technique (pas de décision clinique demandée) : cas de test embarqués incomplets : " + ", ".join(tech) + ".*")
        L.append("")
    fl = flags(r)
    L.append("**Points à vérifier :** " + ("aucun repéré automatiquement." if not fl else ""))
    for x in fl:
        L.append(f"- ⚠ {x}")
    L.append("")
    av = AVIS.get(r["rule_id"])
    if av:
        L.append(f"**Avis proposé (expert, à confirmer par le relecteur) : {av['proposition']}.** {av['texte']}")
        L.append("")
    L.append("**Décision du relecteur :** ☐ OK  ☐ À corriger : ……………………………………………………")
    L.append("")
    L.append("---")
    L.append("")
    return L, fl


sevs = A.severity.split(",")
sel = [r for r in RULES if r["severity"] in sevs]
sel.sort(key=lambda r: (sevs.index(r["severity"]), KIND_ORDER.index(r["kind"]), r["domain"], r["rule_id"]))
body, summary = [], []
for i, r in enumerate(sel, 1):
    L, fl = card(i, r)
    body += L
    summary.append((i, r, fl))

H = ["# Relecture des règles " + " et ".join(SEV[s] + "s" for s in sevs) + " du moteur clinique", "",
     "Document généré par `scripts/relecture_regles.py` (ne pas modifier à la main : relancer le script). Une fiche par règle, "
     "classée par gravité puis par type (urgences, alertes, critères diagnostiques, recommandations, informations). "
     "Le moteur évalue en logique à trois valeurs : une donnée utile non renseignée rend la règle « indéterminée » (rien n'est "
     "affiché comme conclusion), jamais « non remplie ». Les seuils numériques portent une ancre recopiée mot pour mot de la "
     "source et contrôlée au chargement.", "",
     *(["**Décision : " + DECISION + "**", ""] if DECISION else []),
     "Pour chaque règle : cocher **OK**, ou noter la correction voulue. Toute correction annule la signature et repasse la "
     "règle en attente de validation jusqu'à une nouvelle signature.", ""]
cnt = {}
for r in sel:
    cnt[(r["severity"], r["kind"])] = cnt.get((r["severity"], r["kind"]), 0) + 1
H.append("| Gravité | " + " | ".join(KIND[k] for k in KIND_ORDER) + " | Total |")
H.append("|---|" + "---|" * (len(KIND_ORDER) + 1))
for s in sevs:
    row = [cnt.get((s, k), 0) for k in KIND_ORDER]
    H.append(f"| {SEV[s]} | " + " | ".join(map(str, row)) + f" | {sum(row)} |")
H.append("")
nflag = [x for x in summary if x[2]]
H.append(f"**{len(sel)} règles**, dont **{len(nflag)}** avec au moins un point à vérifier repéré automatiquement. "
         + ("Couverture par le dossier de l'application calculée depuis l'adaptateur." if FED is not None else
            "Couverture par le dossier non calculée (option --app absente)."))
H.append("")
todo = [(i, r) for i, r, _ in summary if AVIS.get(r["rule_id"], {}).get("proposition", "").startswith(("à corriger", "à discuter", "corrigé"))]
if todo:
    H.append("## Corrections issues de la relecture")
    H.append("")
    for i, r in todo:
        H.append(f"- **{i}. `{r['rule_id']}`** ({AVIS[r['rule_id']]['proposition']}) : {AVIS[r['rule_id']]['texte']}")
    H.append("")
    H.append("Les autres avis proposés (« OK ») figurent dans chaque fiche. Les règles sans avis n'ont pas été commentées "
             "individuellement : relecture du relecteur seulement.")
    H.append("")
H.append("## Sommaire et points à vérifier")
H.append("")
H.append("| # | Règle | Type | Gravité | Points repérés automatiquement | Avis proposé |")
H.append("|---|---|---|---|---|---|")
for i, r, fl in summary:
    short = "; ".join(x.split(" : ")[0].split(" (")[0].rstrip(".") for x in fl) or "—"
    av = AVIS.get(r["rule_id"], {}).get("proposition", "—")
    H.append(f"| {i} | `{r['rule_id']}` {r['title'][:70]} | {KIND[r['kind']]} | {SEV[r['severity']]} | {short} | {av} |")
H.append("")
H.append("## Fiches")
H.append("")
with open(A.out, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(H + body).rstrip() + "\n")
print(f"{len(sel)} règles, {len(nflag)} avec points à vérifier -> {A.out}")
kinds = {}
for _, _, fl in summary:
    for x in fl:
        k = x.split(" : ")[0].split(" (")[0][:60]
        kinds[k] = kinds.get(k, 0) + 1
for k, n in sorted(kinds.items(), key=lambda x: -x[1]):
    print(f"  {n:3d}  {k}")
