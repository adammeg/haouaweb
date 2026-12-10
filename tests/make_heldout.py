# -*- coding: utf-8 -*-
"""Jeu d'évaluation « hors réglage » : rédigé après la mise au point du moteur, avec des formulations nouvelles."""
import json
OK, AB, OOS = "ok", "abstain", "out_of_scope"
C = []
def add(t, q, status, **kw):
    C.append({"type": t, "q": q, "expect": dict(status=status, **kw)})

for q, i, s in [
 ("Quelle société savante faut-il pour la cholestase intrahépatique ?", "OB-32", "EASL · CNGOF · AFEF"),
 ("Protocole pour l'hyperémèse gravidique : quelle société ?", "OB-18", "CNGOF · RCOG"),
 ("Qui fait référence pour les cancers de la vulve ?", "ON-08", "ESGO · ESTRO · SIOPe"),
 ("Sociétés pour la drépanocytose", "OB-29", "SFH · RCOG · TIF"),
 ("Quelle société pour la torsion d'annexe ?", "GY-19", "IOTA · ACRad · ESGO · ISUOG · CNGOF"),
 ("Source de référence pour les anomalies müllériennes", "GY-10", "ESHRE · ESGE · ASRM"),
 ("Quelles sociétés pour la ventouse et les forceps ?", "OB-67", "CNGOF · RCOG"),
 ("Sociétés pour l'hystérectomie", "GY-15", "CNGOF · ESGE · ACOG"),
 ("Sources pour le VIH pendant la grossesse", "OB-45", "ANRS-MIE · EACS · BHIVA"),
 ("Quelle société pour le don d'ovocytes ?", "PM-15", "ABM · ESHRE · FFC"),
 ("Sociétés pour les échecs d'implantation", "PM-10", "ESHRE"),
 ("Sources pour la santé mentale périnatale", "OB-37", "HAS · SMF · CNGOF"),
 ("Quelle société pour les troubles sexuels féminins ?", "GY-30", "ISSWSH · ESSM · SFSC"),
 ("Sources pour la chirurgie bariatrique", "OB-36", "HAS · CNGOF"),
 ("Sociétés pour le syndrome de Turner", "GY-08", "ESE · SFEDP · ESPE"),
 ("Sociétés pour la tuberculose pendant la grossesse", "OB-34", "GINA · SPLF"),
 ("Quelle société pour les kystes ovariens ?", "GY-19", "IOTA · ACRad · ESGO · ISUOG · CNGOF"),
 ("Quelle société pour les kystes de l'ovaire ?", "GY-19", "IOTA · ACRad · ESGO · ISUOG · CNGOF"),
 ("Sources pour la pré-éclampsie", "OB-20", "ISSHP · CNGOF · SFAR · FIGO"),
 ("Sources pour le cancer de l'ovaire", "ON-06", "ESGO · ESMO · ESP · FIGO"),
 ("Quelles sont les sources pour la grossesse prolongée ?", "OB-54", "CNGOF · HAS"),
 ("Sources pour le lupus et le SAPL", "OB-27", "EULAR · ACRheum · SNFMI"),
 ("Sociétés pour l'obésité", "OB-36", "HAS · CNGOF"),
 ("Quelle société pour la vasectomie ?", "GY-28", "HAS · CNGOF · AFU"),
 ("Quelle société pour l'allo-immunisation rhésus ?", "OB-56", "CNGOF · RCOG"),
 ("Sources pour le placenta accreta", "OB-50", "CNGOF · FIGO · ACOG · SMFM"),
 ("Quelle société pour l'accouchement du siège ?", "OB-65", "CNGOF · RCOG"),
 ("Sources pour la toxoplasmose", "OB-41", "CNR · HAS · CNGOF"),
 ("Quelle société pour la lactation et le sein douloureux ?", "ON-12", "SFSPM · CNGOF"),
]:
    add("sources", q, OK, first_id=i, contains=[s])
add("documents", "Documents de référence pour le placenta praevia", OK, first_id="OB-50", contains=["FIGO – Guidelines on placenta accreta spectrum disorders (3 parties, 2018)"])
add("documents", "Documents de référence pour la contraception d'urgence", OK, first_id="GY-27", contains=["HAS – Contraception d'urgence"])
add("documents", "Quelles références pour la mort fœtale ?", OK, first_id="OB-83", contains=["CNGOF – RPC Mort fœtale in utero (2010)"])
add("priority", "Priorité du syndrome prémenstruel", OK, first_id="GY-03", contains=["Priorité : P2"])
add("priority", "Quelle est la priorité de l'IVG ?", OK, first_id="GY-29", contains=["Priorité : P1"])
add("multi", "Quelle société pour l'endométriose et la douleur pelvienne chronique ?", OK, contains=["GY-16", "GY-17"])
add("society_definition", "Que signifie SFAR ?", OK, contains=["Société française d'anesthésie et de réanimation"])
add("society_definition", "Que veut dire GGC ?", OK, contains=["Groupe génétique et cancer"])
add("society_definition", "Que signifie OAA ?", OK, contains=["Obstetric Anaesthetists' Association"])
add("society_definition", "Que dit le document sur le CRAT ?", OK, contains=["Centre de référence sur les agents tératogènes"])
add("society_coverage", "Quelles pathologies cite l'ADA ?", OK, contains=["est citée dans"])
add("society_role", "Quels documents de la RCOG pour la prééclampsie ?", OK, first_id="OB-20", contains=["RCOG n'est pas citée comme source pour cette entrée", "Aucun document de cette société"])
add("version", "Quelle est la dernière version à utiliser pour les cancers du col ?", OK, contains=["update 2023"])
add("count", "Combien d'entrées dans la partie PMA ?", OK, contains=["18 entrées"])
add("metadata", "Quel champ de métadonnées pour la licence ?", OK, contains=["autorisation écrite"])
add("license", "Que dit le document sur la licence de l'OMS ?", OK, contains=["BY-NC-SA 3.0 IGO"])
add("clinical", "Posologie du méthotrexate dans la GEU", OK, first_id="OB-16", contains=["ne contient pas de contenu clinique"], not_contains=[" mg"])
add("clinical", "Quel traitement pour la drépanocytose ?", OK, first_id="OB-29", contains=["ne contient pas de contenu clinique"])
for q in ["Sources pour la schizophrénie", "Quel est le meilleur restaurant à Tunis ?", "Quel est l'âge idéal pour avoir un enfant ?",
          "Hello", "Quelle société pour l'acné ?", "Recette de la tarte aux pommes"]:
    add("abstain", q, [AB, OOS], contains=["Je ne trouve pas cette information dans le document"])
json.dump(C, open("heldout_questions.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(C), "cas")
