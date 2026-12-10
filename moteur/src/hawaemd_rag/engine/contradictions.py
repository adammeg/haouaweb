# -*- coding: utf-8 -*-
"""Module 13 — contradictions. Aucune contradiction importante n'est résolue automatiquement : elle est classée
(type, gravité, source, statut de résolution) et rendue au médecin. Les contrôles ci-dessous sont logiques (cohérence
des données), pas des seuils cliniques."""
from typing import List

from .context import PatientContext


def _c(kind, severity, detail, vars_, consequence):
    return {"type": kind, "severity": severity, "detail": detail, "variables": vars_,
            "consequence": consequence, "resolution_status": "unresolved", "source": "données saisies"}


def detect(ctx: PatientContext) -> List[dict]:
    out = []
    for c in ctx.conflicts:
        out.append(_c(c["kind"], "high", c["detail"], [c["var"]],
                      "variable traitée comme inconnue par toutes les règles et tous les scores"))
    for c in getattr(ctx, "implication_conflicts", []):   # implications.json (défaut D5) : la saisie est conservée
        out.append(_c("implication_contradicted", "moderate",
                      "« %s » est noté, mais « %s » est noté « non » ; or le premier implique le second." % (
                          ctx.vd[c["if"]]["label"], ctx.vd[c["then"]]["label"]),
                      [c["if"], c["then"]], "saisies conservées telles quelles ; à vérifier par le médecin"))
    g = ctx.get
    if g("pregnant").known and g("pregnant").value is False and g("ga_days").known:
        out.append(_c("pregnancy_status_vs_ga", "high", "Grossesse notée « non » mais un âge gestationnel actuel est saisi.",
                      ["pregnant", "ga_days"], "règles dépendant de la grossesse non fiables"))
    if g("pregnant").known and g("pregnant").value is True and g("postpartum").known and g("postpartum").value is True:
        out.append(_c("pregnant_and_postpartum", "high", "Grossesse en cours et post-partum notés simultanément.",
                      ["pregnant", "postpartum"], "phase anténatale / postnatale indéterminée"))
    if g("parity").known and g("gravidity").known and g("parity").value > g("gravidity").value:
        out.append(_c("parity_gt_gravidity", "moderate", "Parité supérieure à la gestité.", ["parity", "gravidity"],
                      "antécédents obstétricaux à vérifier"))
    if g("ga_days").known and g("pregnant").known and g("pregnant").value is True and g("ga_days").value > 315:
        out.append(_c("ga_out_of_range", "high", "Âge gestationnel vieilli au-delà de 45 SA : datation ou statut de grossesse "
                      "à mettre à jour.", ["ga_days"], "âge gestationnel inutilisable"))
    hdp, pe = g("hdp_diagnosis"), g("preeclampsia_current")
    if hdp.known and hdp.value is False and pe.known and pe.value is True:
        out.append(_c("diagnosis_inconsistency", "moderate", "Prééclampsie notée alors qu'aucun trouble hypertensif de la "
                      "grossesse n'est noté.", ["hdp_diagnosis", "preeclampsia_current"], "population miniPIERS incertaine"))
    # ---- cohérence avec les règles d'urgence et le score MTEV (logique validée le 05/12/2026)
    def is_(var, val):
        v = g(var)
        return v.known and v.value is val

    ongoing_pregnancy = is_("pregnant", True) and is_("postpartum", False)
    no_pregnancy_context = is_("pregnant", False) and is_("postpartum", False)
    if is_("postpartum_haemorrhage", True) and ongoing_pregnancy:
        out.append(_c("event_vs_phase", "high", "Hémorragie du post-partum saisie alors que la grossesse est en cours et le "
                      "post-partum noté « non ».", ["postpartum_haemorrhage", "pregnant", "postpartum"],
                      "nature du saignement à préciser (anténatal ou du post-partum) : l'alerte HPP reste affichée"))
    for var, label in (("cord_prolapse", "Procidence du cordon"), ("antepartum_haemorrhage", "Hémorragie anténatale")):
        if is_(var, True) and is_("pregnant", False):
            out.append(_c("event_vs_phase", "high", "%s saisie alors que la grossesse est notée « non »." % label,
                          [var, "pregnant"], "statut de grossesse à vérifier : la règle d'urgence est non applicable"))
    if is_("eclampsia", True) and no_pregnancy_context:
        out.append(_c("event_vs_phase", "high", "Éclampsie saisie alors que ni grossesse ni post-partum ne sont notés.",
                      ["eclampsia", "pregnant", "postpartum"], "statut obstétrical à vérifier : la règle d'urgence est non applicable"))
    if ongoing_pregnancy:
        birth = [v for v, spec in ctx.vd.vars.items() if spec.get("phase") == "birth" and is_(v, True)]
        if birth:
            out.append(_c("event_vs_phase", "moderate", "Événement de l'accouchement saisi alors que la grossesse est en cours "
                          "et le post-partum noté « non ».", birth + ["pregnant", "postpartum"],
                          "facteurs non comptés dans le score MTEV anténatal (non applicables avant la naissance)"))
    if is_("pregnancy_test_positive", False) and is_("pregnant", True):
        out.append(_c("test_vs_status", "moderate", "Test de grossesse noté négatif alors que la grossesse est notée en cours.",
                      ["pregnancy_test_positive", "pregnant"], "règles de début de grossesse et différentiel à vérifier"))
    if g("pregnancy_trimester").known and is_("pregnant", False):
        out.append(_c("pregnancy_status_vs_trimester", "moderate", "Trimestre de grossesse saisi alors que la grossesse est notée « non ».",
                      ["pregnancy_trimester", "pregnant"], "seuil d'anémie de la grossesse non applicable"))
    if is_("postpartum", True) and g("ga_days").known:
        out.append(_c("temporal_inconsistency", "moderate", "Âge gestationnel encore vieilli alors que le post-partum est noté.",
                      ["ga_days", "postpartum"], "terme sans objet après la naissance : retirer ou dater la naissance"))
    if is_("preconception_context", True) and is_("pregnant", True):
        out.append(_c("preconception_vs_pregnancy", "moderate", "Consultation préconceptionnelle notée alors que la grossesse "
                      "est notée en cours.", ["preconception_context", "pregnant"],
                      "objectifs préconceptionnels ou de grossesse (diabète) à choisir après vérification"))
    if is_("stillbirth_current", True) and is_("twin_single_fetal_death", True):
        out.append(_c("twin_fetal_death_vs_stillbirth", "high", "Mort d'un seul jumeau notée en même temps qu'une mort "
                      "fœtale de la grossesse.", ["stillbirth_current", "twin_single_fetal_death"],
                      "règles de déclenchement et de post-partum de la mort fœtale non applicables au jumeau survivant"))
    if is_("menarche_occurred", False) and g("years_since_menarche").known:
        out.append(_c("menarche_inconsistency", "moderate", "Ménarche notée absente alors qu'une durée depuis la ménarche est saisie.",
                      ["menarche_occurred", "years_since_menarche"], "définition des cycles irréguliers (SOPK) à vérifier"))
    if g("ogtt_75g_ga_completed_weeks").known and g("ga_days").known and \
            g("ogtt_75g_ga_completed_weeks").value > g("ga_days").value // 7:
        out.append(_c("temporal_inconsistency", "moderate", "HGPO datée d'un terme postérieur au terme actuel.",
                      ["ogtt_75g_ga_completed_weeks", "ga_days"], "fenêtre de l'HGPO non fiable"))
    return out
