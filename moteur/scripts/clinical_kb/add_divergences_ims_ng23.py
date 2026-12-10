"""Cross-reference IMS 2025 (menopause) and NICE NG23 (2026 update) on shared clinical questions.

Usage: python -I add_divergences_ims_ng23.py <out_dir>

Written only from the texts already extracted in recommendations.jsonl (no outside knowledge). Each item lists the
recommendation ids on both sides; their wording and rating are re-read from the records at run time and quoted in the
chunk, so the comparison always shows the source statements. The two grading systems differ (NICE: offer/consider
wording; IMS: GRADE level + A-D / GPP / KM): strengths are reported side by side, never converted into one another.
Idempotent: previous IMS<->NG23 annotations and chunks are removed before writing.
"""
import json, os, sys

out_dir = sys.argv[1]
TAG = "[IMS 2025 ↔ NICE NG23]"
ITEMS = [
    ("Diagnostic de l'IOP : nombre de dosages de FSH et seuil", "Divergence",
     ["1.7.2", "1.7.3"], ["S22-02", "S22-03", "S2-06"],
     "NICE exige une FSH élevée sur 2 prélèvements à 4-6 semaines d'intervalle et interdit le diagnostic sur un seul dosage, sans fixer de seuil. "
     "L'IMS (reprenant l'ESHRE 2024) retient 4 mois de troubles du cycle et une FSH > 25 UI/l, le second dosage n'étant requis qu'en cas de doute (section 22) ; la section 2 parle toutefois de valeurs de FSH « confirmées » > 25 UI/l."),
    ("Recours aux dosages hormonaux entre 40 et 45 ans", "Divergence partielle",
     ["1.3.6", "1.3.1"], ["S2-02", "S2-03"],
     "NICE propose (« consider ») la FSH pour confirmer la ménopause entre 40 et 45 ans en cas de symptômes et de modification du cycle. "
     "L'IMS fait de la ménopause un diagnostic clinique : estradiol, FSH et AMH ne sont que des critères d'appoint, ou principaux seulement si la femme ne peut pas être stadifiée sur le cycle. "
     "Concordance à partir de 45 ans (NICE 1.3.1 : pas de biologie)."),
    ("Âge et critère du cycle pour évoquer la transition ménopausique", "Nuance",
     ["1.3.1"], ["S2-05"],
     "NICE identifie la périménopause à partir de 45 ans en présence de bouffées vasomotrices récentes et de modifications du cycle. "
     "L'IMS demande une évaluation du stade dès 40 ans en cas de bouffées vasomotrices modérées à sévères, quelles que soient les modifications du cycle."),
    ("THM et prévention cardiovasculaire", "Divergence",
     ["1.6.4"], ["S9-02", "S9-04"],
     "NICE : ne pas proposer de THM pour la prévention primaire ou secondaire des maladies cardiovasculaires. "
     "L'IMS : chez les femmes de moins de 60 ans ou à moins de 10 ans de la ménopause, l'estrogénothérapie réduit la maladie coronaire et la mortalité totale, et ce bénéfice doit entrer dans la décision d'initier un THM ; "
     "un THM prescrit uniquement pour la prévention primaire coronaire reste « off label ». Point commun : aucun des deux ne retient la prévention cardiovasculaire comme indication isolée."),
    ("THM et prévention de la démence", "Divergence (IOP / ménopause précoce)",
     ["1.6.5"], ["S19-07", "S11-02"],
     "NICE : ne pas proposer de THM pour prévenir la démence (pas d'exception mentionnée dans cette recommandation). "
     "L'IMS : THM non recommandé pour prévenir ou traiter le déclin cognitif, sauf en cas d'IOP ou de ménopause précoce ; un énoncé IMS publié sans cotation soutient l'estrogénothérapie pour prévenir la démence dans ces situations."),
    ("Testostérone et baisse du désir sexuel", "Divergence",
     ["1.5.25"], ["S20-03", "S20-04", "S5-41", "S20-05"],
     "NICE : envisager la testostérone en cas de baisse du désir liée à la ménopause si le THM seul est inefficace. "
     "L'IMS : indication fondée sur un diagnostic de trouble du désir sexuel hypoactif (HSDD) postménopausique, après évaluation biopsychosociale, par voie transdermique et à dose physiologique ; "
     "aucune autre indication. La condition d'échec préalable du THM n'apparaît pas dans les énoncés IMS extraits."),
    ("Risque thromboembolique veineux et voie d'administration", "Divergence",
     ["1.5.28", "1.5.29"], ["S10-03", "S10-04", "S10-05"],
     "NICE : envisager la voie transdermique en cas de risque thromboembolique accru (dont IMC > 30) ; en cas de risque élevé (antécédents familiaux forts, thrombophilie héréditaire), envisager un avis d'hématologue avant tout THM. "
     "L'IMS : estrogène oral non recommandé en cas de risque accru ; la voie transdermique n'augmente pas le risque, même avec thrombophilie ou antécédent de MTEV, et elle est recommandée chez les femmes à haut risque, sans étape d'avis hématologique."),
    ("Antagonistes des récepteurs de la neurokinine", "Nuance (périmètre)",
     ["1.5.3"], ["S4b-03", "S4b-04", "S4b-05"],
     "NICE (renvoi au TA1143, 2026) : fézolinétant en option pour les bouffées vasomotrices modérées à sévères quand le THM ne convient pas. "
     "L'IMS : ces traitements sont une option non hormonale à privilégier (message clé) et vise aussi l'élinzanétant, que NG23 ne traite pas. Les deux textes les placent en alternative non hormonale."),
    ("Traitements complémentaires (cimicifuga, isoflavones)", "Divergence (sécurité)",
     ["1.4.6", "1.4.7"], ["S24-11", "S24-12", "S24-14"],
     "NICE : un effet sur les bouffées vasomotrices est possible, mais la sécurité des préparations est incertaine et variable, avec des interactions rapportées. "
     "L'IMS : cimicifuga et isoflavones de soja peuvent être envisagés ; l'extrait isopropanolique de cimicifuga paraît sûr à court terme (3 à 6 mois)."),
    ("TCC et bouffées vasomotrices", "Concordance (force exprimée différemment)",
     ["1.5.2"], ["S23-01", "S23-03"],
     "Même sens. NICE formule « consider » (recommandation conditionnelle) ; l'IMS cote la TCC grade A avec un niveau de preuve élevé, y compris après cancer du sein. "
     "Les systèmes de cotation diffèrent et ne sont pas convertibles."),
    ("Syndrome génito-urinaire après cancer du sein", "Concordance (nuance)",
     ["1.5.14", "1.5.15", "1.5.16"], ["S5-53", "S5-54", "S12-23", "S12-24"],
     "Même stratégie : non hormonal en première intention, estrogène vaginal envisageable ensuite, avis d'un spécialiste du cancer du sein si la patiente est sous inhibiteur de l'aromatase. "
     "L'IMS cite aussi la DHEA et l'ospémifène dans cette population et juge l'estrogène vaginal sûr sous tamoxifène (grade B)."),
    ("Laser vaginal", "Concordance",
     ["1.5.20"], ["S5-56"],
     "NICE : ne pas proposer le laser vaginal hors essai randomisé. L'IMS : preuves insuffisantes pour le recommander."),
    ("Traitement hormonal de l'IOP", "Concordance (nuance)",
     ["1.7.6", "1.7.7"], ["S22-12", "S22-15"],
     "Même principe : THM ou contraceptif combiné, poursuivi au moins jusqu'à l'âge habituel de la ménopause. L'IMS ajoute que des doses plus élevées peuvent être nécessaires."),
    ("Définition de la ménopause précoce", "Concordance",
     ["1.2.7"], ["S2-07"],
     "Même définition : ménopause entre 40 et 44 ans (NICE) / entre 40 et < 45 ans (IMS)."),
]

path = os.path.join(out_dir, "recommendations.jsonl")
rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
by_id = {r["recommendation_id"]: r for r in rows}
nid = lambda x: f"NICE-NG23-2026-{x}"
iid = lambda x: f"IMS-MENOPAUSE-2025-{x}"
for _, _, n, i, _ in ITEMS:
    for x in [nid(a) for a in n] + [iid(b) for b in i]:
        assert x in by_id, x

# clean previous runs (idempotence)
for r in rows:
    d = r.get("divergences")
    if isinstance(d, str) and TAG in d:
        parts = [p for p in d.split(" | ") if not p.startswith(TAG)]
        r["divergences"] = " | ".join(parts) or None


def label(r):
    if r["source_document_id"].startswith("NICE"):
        return f"NICE NG23 {r['recommendation_id'].split('-2026-')[1]} [{r.get('version_tag') or 'sans balise'}]"
    lv = r.get("ims_level") or ""
    return f"IMS 2025 {r['recommendation_id'].split('-2025-')[1]} [{(lv + ' ') if lv else ''}{r.get('ims_grade') or 'non coté'}]"


chunks = []
for k, (theme, kind, n, i, text) in enumerate(ITEMS, 1):
    ids = [nid(a) for a in n] + [iid(b) for b in i]
    note = f"{TAG} {kind} - {theme} : {text} (NICE {', '.join(n)} ; IMS {', '.join(i)})"
    for x in ids:
        r = by_id[x]
        r["divergences"] = (r["divergences"] + " | " + note) if r.get("divergences") else note
    quotes = "\n".join(f"- {label(by_id[x])} : {by_id[x]['recommendation_text']}" for x in ids)
    chunks.append({
        "chunk_id": f"DIV-IMS2025-NG23-{k:02d}", "chunk_type": "divergence",
        "text": f"Comparaison IMS 2025 / NICE NG23 (2026) - {theme} - {kind}.\n{text}\nÉnoncés sources :\n{quotes}",
        "source_society": "IMS / NICE (comparaison)", "source_document_id": "IMS-MENOPAUSE-2025",
        "compared_document_ids": ["IMS-MENOPAUSE-2025", "NICE-NG23-2026"],
        "document_title": "Comparaison IMS 2025 - NICE NG23", "document_version": "IMS Climacteric 2025 (corrigé 2026) ; NICE NG23 mise à jour du 15/04/2026",
        "publication_date": None, "source_url": [by_id[iid(i[0])]["source_url"], by_id[nid(n[0])]["source_url"]],
        "source_page": "; ".join(sorted({by_id[x]["source_page"] for x in ids if by_id[x].get("source_page")})),
        "domain": "Gynécologie", "specialty": "Gynécologie / ménopause", "pathology_id": by_id[iid(i[0])]["pathology_id"],
        "pathology_name": by_id[iid(i[0])]["pathology_name"], "recommendation_ids": ids, "clinical_question": theme,
        "divergence_type": kind, "language": "fr+en",
        "extraction_status": "VERIFIED" if all(by_id[x]["extraction_status"] == "VERIFIED" for x in ids) else "PARTIALLY_VERIFIED"})

with open(path, "w", encoding="utf-8", newline="\n") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
cp = os.path.join(out_dir, "clinical_chunks.jsonl")
ch = [l.rstrip("\n") for l in open(cp, encoding="utf-8") if l.strip() and not json.loads(l)["chunk_id"].startswith("DIV-IMS2025-NG23-")]
with open(cp, "w", encoding="utf-8", newline="\n") as f:
    for l in ch:
        f.write(l + "\n")
    for c in chunks:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")
from collections import Counter
print(len(ITEMS), "items", dict(Counter(k.split(" (")[0] for _, k, _, _, _ in ITEMS)),
      "| records annotated:", len({x for _, _, n, i, _ in ITEMS for x in [nid(a) for a in n] + [iid(b) for b in i]}))
