# Couverture du moteur clinique par fiche du référentiel

Généré par `python -m hawaemd_rag.engine coverage` le 2026-12-10. Recommandations = recommandations VERIFIED de la base clinique rattachées à la fiche (principale ou liée) ; chunks = passages de la base ; règles / scores = logique exécutable encodée dans le moteur.

| Fiche | Intitulé | Partie | Recommandations vérifiées | Chunks | Règles | Scores | Statut moteur |
|---|---|---|---|---|---|---|---|
| OB-01 | Consultation préconceptionnelle et prévention primaire | Obstétrique | 21 | 0 | 3 | 0 | règles/scores validés |
| OB-02 | Suivi de la grossesse normale | Obstétrique | 177 | 66 | 2 | 0 | règles/scores validés |
| OB-03 | Grossesse après 35 ans (âge maternel avancé) | Obstétrique | 10 | 2 | 1 | 0 | règles/scores validés |
| OB-04 | Nutrition, prise de poids, supplémentation et activité physique | Obstétrique | 55 | 2 | 1 | 0 | règles/scores validés |
| OB-05 | Vaccination et prévention des infections pendant la grossesse | Obstétrique | 21 | 0 | 1 | 0 | règles/scores validés |
| OB-06 | Tabac, alcool, cannabis, opioïdes et autres addictions | Obstétrique | 135 | 66 | 2 | 0 | règles/scores validés |
| OB-07 | Médicaments, imagerie et chirurgie non obstétricale pendant la grossesse et l’allaitement | Obstétrique | 24 | 3 | 2 | 0 | règles/scores validés |
| OB-08 | Dépistage de la trisomie 21 et des aneuploïdies | Obstétrique | 10 | 0 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| OB-09 | Diagnostic prénatal invasif et génétique fœtale | Obstétrique | 23 | 0 | 1 | 0 | règles/scores validés |
| OB-10 | Conseil génétique, dépistage des porteurs et maladies héréditaires fréquentes | Obstétrique | 33 | 15 | 1 | 0 | règles/scores validés |
| OB-11 | Malformations fœtales (pathologie structurelle) | Obstétrique | 34 | 0 | 4 | 0 | règles/scores validés |
| OB-12 | Thérapie et chirurgie fœtales | Obstétrique | 25 | 0 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| OB-13 | Interruption médicale de grossesse (IMG) et soins palliatifs périnataux | Obstétrique | 13 | 3 | 1 | 0 | règles/scores validés |
| OB-14 | Fausse couche spontanée du premier trimestre | Obstétrique | 81 | 19 | 2 | 0 | règles/scores validés |
| OB-15 | Fausses couches à répétition | Obstétrique | 81 | 21 | 4 | 0 | règles/scores validés |
| OB-16 | Grossesse extra-utérine et grossesse de localisation indéterminée | Obstétrique | 72 | 49 | 5 | 0 | règles/scores validés |
| OB-17 | Môle hydatiforme et néoplasie trophoblastique gestationnelle | Obstétrique | 0 | 0 | 0 | 0 | MISSING (aucune source) |
| OB-18 | Nausées et vomissements de la grossesse, hyperémèse gravidique | Obstétrique | 9 | 1 | 1 | 0 | règles/scores validés |
| OB-19 | HTA chronique et HTA gestationnelle | Obstétrique | 26 | 9 | 4 | 0 | règles/scores en attente de validation |
| OB-20 | Prééclampsie, éclampsie et HELLP syndrome | Obstétrique | 42 | 10 | 8 | 1 | règles/scores en attente de validation |
| OB-21 | Diabète gestationnel | Obstétrique | 18 | 3 | 2 | 0 | règles/scores validés |
| OB-22 | Diabète prégestationnel (type 1 et type 2) | Obstétrique | 25 | 9 | 11 | 0 | règles/scores validés |
| OB-23 | Dysthyroïdies et grossesse | Obstétrique | 96 | 32 | 9 | 0 | règles/scores validés |
| OB-24 | Autres endocrinopathies maternelles | Obstétrique | 24 | 6 | 1 | 0 | règles/scores validés |
| OB-25 | Cardiopathies et grossesse | Obstétrique | 177 | 50 | 4 | 0 | règles/scores validés |
| OB-26 | Maladie thromboembolique veineuse et thrombophilies | Obstétrique | 118 | 32 | 3 | 1 | règles/scores validés |
| OB-27 | Syndrome des antiphospholipides, lupus et maladies auto-immunes | Obstétrique | 22 | 14 | 1 | 0 | règles/scores validés |
| OB-28 | Anémie ferriprive et carence martiale | Obstétrique | 27 | 20 | 0 | 1 | règles/scores validés |
| OB-29 | Hémoglobinopathies : drépanocytose et thalassémies | Obstétrique | 54 | 7 | 1 | 0 | règles/scores validés |
| OB-30 | Thrombopénies et troubles de l’hémostase | Obstétrique | 12 | 8 | 2 | 0 | règles/scores validés |
| OB-31 | Infections urinaires et pathologies néphro-urologiques | Obstétrique | 122 | 12 | 5 | 0 | règles/scores validés |
| OB-32 | Hépatopathies de la grossesse | Obstétrique | 39 | 17 | 4 | 0 | règles/scores validés |
| OB-33 | Neurologie : épilepsie, migraine, sclérose en plaques, AVC | Obstétrique | 0 | 21 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| OB-34 | Asthme et pathologies respiratoires | Obstétrique | 53 | 26 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| OB-35 | Pathologies digestives et chirurgicales pendant la grossesse | Obstétrique | 10 | 5 | 2 | 0 | règles/scores validés |
| OB-36 | Obésité et chirurgie bariatrique | Obstétrique | 175 | 54 | 1 | 1 | règles/scores validés |
| OB-37 | Santé mentale périnatale | Obstétrique | 111 | 25 | 5 | 0 | règles/scores validés |
| OB-38 | Violences, précarité et vulnérabilités | Obstétrique | 38 | 13 | 2 | 0 | règles/scores validés |
| OB-39 | Dermatoses de la grossesse | Obstétrique | 39 | 0 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| OB-40 | Infection à cytomégalovirus (CMV) | Obstétrique | 23 | 7 | 1 | 0 | règles/scores validés |
| OB-41 | Toxoplasmose | Obstétrique | 20 | 5 | 1 | 0 | règles/scores validés |
| OB-42 | Varicelle, rubéole, parvovirus B19, rougeole | Obstétrique | 58 | 15 | 3 | 0 | règles/scores validés |
| OB-43 | Herpès génital et herpès néonatal | Obstétrique | 14 | 29 | 2 | 0 | règles/scores validés |
| OB-44 | Syphilis et grossesse | Obstétrique | 27 | 94 | 7 | 0 | règles/scores validés |
| OB-45 | Infection par le VIH et grossesse | Obstétrique | 66 | 44 | 3 | 0 | règles/scores validés |
| OB-46 | Hépatites B et C | Obstétrique | 4 | 4 | 2 | 0 | règles/scores validés |
| OB-47 | Streptocoque B, infection intra-amniotique et infections néonatales précoces | Obstétrique | 23 | 4 | 1 | 0 | règles/scores validés |
| OB-48 | Sepsis maternel et infections puerpérales | Obstétrique | 1 | 2 | 4 | 0 | règles/scores validés |
| OB-49 | Paludisme, Zika et infections tropicales (voyage) | Obstétrique | 11 | 11 | 1 | 0 | règles/scores validés |
| OB-50 | Placenta praevia, placenta accreta spectrum (PAS), vasa praevia | Obstétrique | 78 | 32 | 1 | 0 | règles/scores validés |
| OB-51 | Hématome rétroplacentaire et hémorragies du 2e/3e trimestre | Obstétrique | 55 | 24 | 1 | 0 | règles/scores validés |
| OB-52 | Restriction de croissance fœtale et petit pour l’âge gestationnel | Obstétrique | 142 | 23 | 10 | 0 | règles/scores validés |
| OB-53 | Macrosomie, hydramnios et oligoamnios | Obstétrique | 28 | 1 | 1 | 0 | règles/scores validés |
| OB-54 | Grossesse prolongée et terme de la naissance | Obstétrique | 34 | 0 | 1 | 0 | règles/scores validés |
| OB-55 | Grossesse gémellaire et multiple | Obstétrique | 54 | 28 | 7 | 0 | règles/scores validés |
| OB-56 | Allo-immunisation et anémie fœtale | Obstétrique | 25 | 4 | 6 | 0 | règles/scores validés |
| OB-57 | Menace d’accouchement prématuré | Obstétrique | 52 | 9 | 6 | 0 | règles/scores validés |
| OB-58 | Prévention de l’accouchement prématuré | Obstétrique | 9 | 2 | 2 | 0 | règles/scores validés |
| OB-59 | Rupture prématurée des membranes | Obstétrique | 26 | 3 | 6 | 0 | règles/scores validés |
| OB-60 | Corticothérapie anténatale, neuroprotection par sulfate de magnésium, naissance périviable | Obstétrique | 38 | 23 | 4 | 0 | règles/scores validés |
| OB-61 | Travail et accouchement normal | Obstétrique | 449 | 96 | 1 | 0 | règles/scores validés |
| OB-62 | Dystocies du travail | Obstétrique | 159 | 0 | 2 | 0 | règles/scores validés |
| OB-63 | Déclenchement du travail | Obstétrique | 71 | 16 | 6 | 0 | règles/scores validés |
| OB-64 | Rythme cardiaque fœtal, asphyxie et encéphalopathie néonatale | Obstétrique | 109 | 21 | 4 | 0 | règles/scores validés |
| OB-65 | Présentation du siège et présentations dystociques | Obstétrique | 86 | 10 | 2 | 0 | règles/scores validés |
| OB-66 | Dystocie des épaules | Obstétrique | 86 | 10 | 3 | 0 | règles/scores validés |
| OB-67 | Extractions instrumentales | Obstétrique | 44 | 0 | 2 | 0 | règles/scores validés |
| OB-68 | Césarienne | Obstétrique | 142 | 19 | 1 | 0 | règles/scores validés |
| OB-69 | Accouchement après césarienne (AVAC/TOLAC) et rupture utérine | Obstétrique | 5 | 1 | 1 | 0 | règles/scores validés |
| OB-70 | Lésions obstétricales du périnée et épisiotomie | Obstétrique | 204 | 29 | 9 | 0 | règles/scores validés |
| OB-71 | Procidence et anomalies du cordon | Obstétrique | 46 | 14 | 1 | 0 | règles/scores validés |
| OB-72 | Analgésie et anesthésie obstétricales | Obstétrique | 43 | 5 | 1 | 0 | règles/scores validés |
| OB-73 | Hémorragie du post-partum | Obstétrique | 52 | 12 | 1 | 0 | règles/scores validés |
| OB-74 | Rétention placentaire, inversion utérine, rupture utérine | Obstétrique | 40 | 1 | 2 | 0 | règles/scores validés |
| OB-75 | Embolie amniotique, collapsus maternel et arrêt cardiaque | Obstétrique | 6 | 0 | 1 | 0 | règles/scores validés |
| OB-76 | Réanimation maternelle, near-miss et mortalité maternelle | Obstétrique | 0 | 6 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| OB-77 | Suites de couches et sortie de maternité | Obstétrique | 174 | 65 | 6 | 0 | règles/scores validés |
| OB-78 | Allaitement maternel | Obstétrique | 31 | 4 | 1 | 0 | règles/scores validés |
| OB-79 | Complications du post-partum | Obstétrique | 159 | 4 | 3 | 0 | règles/scores validés |
| OB-80 | Rééducation périnéale et plancher pelvien du post-partum | Obstétrique | 99 | 0 | 1 | 0 | règles/scores validés |
| OB-81 | Réanimation du nouveau-né en salle de naissance | Obstétrique | 73 | 38 | 1 | 0 | règles/scores validés |
| OB-82 | Nouveau-né à risque en suites de naissance | Obstétrique | 2 | 0 | 2 | 0 | règles/scores validés |
| OB-83 | Mort fœtale in utero et deuil périnatal | Obstétrique | 87 | 56 | 9 | 0 | règles/scores validés |
| OB-84 | Organisation des soins périnatals | Obstétrique | 0 | 4 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| GY-01 | Saignements utérins anormaux (SUA) | Gynécologie | 71 | 10 | 5 | 0 | règles/scores validés |
| GY-02 | Aménorrhées et oligo-aménorrhées | Gynécologie | 4 | 1 | 1 | 0 | règles/scores validés |
| GY-03 | Dysménorrhée, syndrome prémenstruel et TDPM | Gynécologie | 46 | 28 | 1 | 0 | règles/scores validés |
| GY-04 | Hyperprolactinémie et adénomes hypophysaires | Gynécologie | 178 | 34 | 4 | 0 | règles/scores validés |
| GY-05 | Syndrome des ovaires polykystiques (SOPK) | Gynécologie | 266 | 72 | 6 | 0 | règles/scores validés |
| GY-06 | Hyperandrogénie, hirsutisme et hyperplasie congénitale des surrénales | Gynécologie | 0 | 0 | 0 | 0 | MISSING (aucune source) |
| GY-07 | Insuffisance ovarienne prématurée (IOP) et ménopause précoce | Gynécologie | 387 | 15 | 3 | 0 | règles/scores validés |
| GY-08 | Syndrome de Turner, dysgénésies gonadiques et variations du développement sexuel (DSD) | Gynécologie | 141 | 53 | 2 | 0 | règles/scores en attente de validation |
| GY-09 | Puberté précoce/retardée et gynécologie de l’enfant et de l’adolescente | Gynécologie | 9 | 1 | 1 | 0 | règles/scores validés |
| GY-10 | Malformations müllériennes et anomalies congénitales de l’appareil génital | Gynécologie | 0 | 28 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| GY-11 | Fibromes utérins | Gynécologie | 71 | 1 | 1 | 0 | règles/scores validés |
| GY-12 | Adénomyose | Gynécologie | 9 | 5 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| GY-13 | Polypes et hyperplasie de l’endomètre | Gynécologie | 63 | 17 | 1 | 0 | règles/scores validés |
| GY-14 | Synéchies utérines, endométrite chronique et cicatrice de césarienne (niche) | Gynécologie | 42 | 0 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| GY-15 | Hystéroscopie et hystérectomie | Gynécologie | 55 | 20 | 2 | 0 | règles/scores en attente de validation |
| GY-16 | Endométriose | Gynécologie | 236 | 93 | 12 | 0 | règles/scores validés |
| GY-17 | Douleurs pelviennes chroniques et dyspareunie | Gynécologie | 27 | 14 | 1 | 0 | règles/scores validés |
| GY-18 | Vulvodynie, vestibulodynie et vaginisme | Gynécologie | 13 | 2 | 1 | 0 | règles/scores validés |
| GY-19 | Kystes ovariens et masses annexielles | Gynécologie | 62 | 35 | 1 | 1 | règles/scores validés |
| GY-20 | Vulvovaginites, cervicites, vaginose bactérienne, candidoses et trichomonase | Gynécologie | 14 | 64 | 3 | 0 | règles/scores validés |
| GY-21 | Infections génitales hautes et abcès tubo-ovarien | Gynécologie | 72 | 29 | 13 | 0 | règles/scores validés |
| GY-22 | Infections sexuellement transmissibles : dépistage, diagnostic, traitement | Gynécologie | 82 | 61 | 10 | 0 | règles/scores validés |
| GY-23 | Infection à HPV, condylomes et lésions associées | Gynécologie | 31 | 12 | 1 | 0 | règles/scores validés |
| GY-24 | Dermatoses vulvaires | Gynécologie | 79 | 16 | 1 | 0 | règles/scores validés |
| GY-25 | Contraception hormonale | Gynécologie | 390 | 25 | 0 | 1 | règles/scores validés |
| GY-26 | Contraception intra-utérine et implants (LARC) | Gynécologie | 390 | 1 | 5 | 0 | règles/scores validés |
| GY-27 | Contraception d’urgence et situations particulières | Gynécologie | 408 | 2 | 1 | 0 | règles/scores validés |
| GY-28 | Stérilisation et contraception définitive | Gynécologie | 28 | 9 | 1 | 0 | règles/scores validés |
| GY-29 | Interruption volontaire de grossesse (IVG) | Gynécologie | 49 | 44 | 7 | 0 | règles/scores validés |
| GY-30 | Dysfonctions sexuelles féminines | Gynécologie | 19 | 3 | 1 | 0 | règles/scores validés |
| GY-31 | Violences sexuelles et mutilations sexuelles féminines (MSF) | Gynécologie | 93 | 21 | 1 | 0 | règles/scores validés |
| GY-32 | Ménopause, périménopause et traitement hormonal | Gynécologie | 668 | 119 | 7 | 0 | règles/scores validés |
| GY-33 | Syndrome génito-urinaire de la ménopause | Gynécologie | 201 | 0 | 3 | 0 | règles/scores validés |
| GY-34 | Ostéoporose postménopausique | Gynécologie | 25 | 7 | 1 | 0 | règles/scores validés |
| GY-35 | Saignements postménopausiques et endomètre épaissi | Gynécologie | 51 | 4 | 2 | 0 | règles/scores validés |
| GY-36 | Incontinence urinaire d’effort, d’urgence et mixte | Gynécologie | 132 | 24 | 6 | 0 | règles/scores validés |
| GY-37 | Prolapsus des organes pelviens | Gynécologie | 78 | 7 | 3 | 0 | règles/scores validés |
| GY-38 | Fistules uro-génitales et obstétricales | Gynécologie | 1 | 27 | 1 | 0 | règles/scores validés |
| GY-39 | Infections urinaires récidivantes, cystites et syndrome de la vessie douloureuse | Gynécologie | 105 | 26 | 2 | 0 | règles/scores validés |
| GY-40 | Incontinence anale et troubles ano-rectaux | Gynécologie | 38 | 0 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| GY-41 | Consultation gynécologique, examen pelvien et bientraitance | Gynécologie | 40 | 40 | 1 | 0 | règles/scores validés |
| GY-42 | Douleur pelvienne aiguë et urgences gynécologiques | Gynécologie | 58 | 5 | 1 | 0 | règles/scores validés |
| GY-43 | Chirurgie gynécologique : prise en charge périopératoire | Gynécologie | 11 | 15 | 1 | 0 | règles/scores validés |
| GY-44 | Santé gynécologique des personnes transgenres et non binaires | Gynécologie | 149 | 27 | 1 | 0 | règles/scores validés |
| ON-01 | Dépistage du cancer du col et vaccination HPV | Oncologie gynécologique et sénologie | 44 | 12 | 4 | 0 | règles/scores validés |
| ON-02 | Lésions précancéreuses du col (CIN, AIS) et colposcopie | Oncologie gynécologique et sénologie | 44 | 17 | 4 | 0 | règles/scores validés |
| ON-03 | Cancer du col de l’utérus | Oncologie gynécologique et sénologie | 160 | 28 | 2 | 0 | règles/scores validés |
| ON-04 | Cancer de l’endomètre | Oncologie gynécologique et sénologie | 114 | 37 | 1 | 1 | règles/scores validés |
| ON-05 | Sarcomes utérins et tumeurs mésenchymateuses | Oncologie gynécologique et sénologie | 126 | 47 | 1 | 0 | règles/scores validés |
| ON-06 | Cancer de l’ovaire, de la trompe et du péritoine | Oncologie gynécologique et sénologie | 6 | 3 | 1 | 0 | règles/scores validés |
| ON-07 | Tumeurs ovariennes borderline, germinales et des cordons sexuels (tumeurs rares) | Oncologie gynécologique et sénologie | 108 | 19 | 1 | 0 | règles/scores validés |
| ON-08 | Cancers de la vulve et du vagin | Oncologie gynécologique et sénologie | 0 | 75 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| ON-09 | Maladie trophoblastique gestationnelle | Oncologie gynécologique et sénologie | 0 | 59 | 0 | 1 | règles/scores validés |
| ON-10 | Prédispositions génétiques aux cancers gynécologiques et mammaires | Oncologie gynécologique et sénologie | 52 | 25 | 10 | 0 | règles/scores validés |
| ON-11 | Cancer du sein : dépistage, diagnostic, traitement et surveillance | Oncologie gynécologique et sénologie | 45 | 24 | 11 | 0 | règles/scores validés |
| ON-12 | Pathologie mammaire bénigne | Oncologie gynécologique et sénologie | 43 | 23 | 1 | 0 | règles/scores validés |
| ON-13 | Cancer et grossesse | Oncologie gynécologique et sénologie | 102 | 19 | 1 | 0 | règles/scores validés |
| ON-14 | Préservation de la fertilité en oncologie (onco-fertilité) | Oncologie gynécologique et sénologie | 101 | 20 | 2 | 0 | règles/scores validés |
| ON-15 | Suites de cancer, soins de support et ménopause induite | Oncologie gynécologique et sénologie | 226 | 0 | 1 | 0 | règles/scores validés |
| PM-01 | Infertilité du couple : définitions, bilan initial et orientation | PMA et médecine de la reproduction | 68 | 25 | 3 | 0 | règles/scores validés |
| PM-02 | Bilan d’infertilité féminine | PMA et médecine de la reproduction | 112 | 14 | 1 | 0 | règles/scores validés |
| PM-03 | Infertilité inexpliquée | PMA et médecine de la reproduction | 62 | 20 | 1 | 0 | règles/scores validés |
| PM-04 | Anovulation et induction de l’ovulation | PMA et médecine de la reproduction | 274 | 4 | 1 | 0 | règles/scores validés |
| PM-05 | Insémination intra-utérine (IIU) | PMA et médecine de la reproduction | 57 | 1 | 1 | 0 | règles/scores validés |
| PM-06 | FIV/ICSI et stimulation ovarienne | PMA et médecine de la reproduction | 200 | 29 | 0 | 2 | règles/scores validés |
| PM-07 | Laboratoire de FIV/ICSI et cryoconservation | PMA et médecine de la reproduction | 262 | 40 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| PM-08 | Transfert embryonnaire, préparation endométriale et soutien lutéal | PMA et médecine de la reproduction | 95 | 6 | 1 | 0 | règles/scores validés |
| PM-09 | Complications de l’AMP | PMA et médecine de la reproduction | 33 | 5 | 2 | 0 | règles/scores validés |
| PM-10 | Échecs d’implantation répétés et add-ons | PMA et médecine de la reproduction | 81 | 76 | 2 | 0 | règles/scores validés |
| PM-11 | Facteur tubaire et hydrosalpinx | PMA et médecine de la reproduction | 11 | 3 | 1 | 0 | règles/scores validés |
| PM-12 | Facteur utérin et chirurgie de la fertilité | PMA et médecine de la reproduction | 118 | 3 | 1 | 0 | règles/scores validés |
| PM-13 | Infertilité masculine | PMA et médecine de la reproduction | 61 | 12 | 1 | 0 | règles/scores validés |
| PM-14 | Préservation de la fertilité non oncologique et autoconservation ovocytaire | PMA et médecine de la reproduction | 89 | 1 | 2 | 0 | règles/scores validés |
| PM-15 | Don de gamètes et d’embryons | PMA et médecine de la reproduction | 110 | 31 | 1 | 0 | règles/scores validés |
| PM-16 | Diagnostic génétique préimplantatoire (PGT) | PMA et médecine de la reproduction | 39 | 290 | 1 | 0 | règles/scores validés |
| PM-17 | AMP et infections virales (VIH, VHB, VHC) | PMA et médecine de la reproduction | 118 | 29 | 1 | 0 | règles/scores validés |
| PM-18 | Psychologie, éthique et droit de la PMA | PMA et médecine de la reproduction | 134 | 47 | 1 | 0 | règles/scores validés |
| EC-01 | Échographie du premier trimestre | Échographie et imagerie | 10 | 5 | 1 | 0 | règles/scores validés |
| EC-02 | Échographie morphologique du deuxième trimestre | Échographie et imagerie | 23 | 23 | 1 | 0 | règles/scores validés |
| EC-03 | Échographie du troisième trimestre et biométrie | Échographie et imagerie | 18 | 9 | 2 | 0 | règles/scores validés |
| EC-04 | Doppler obstétrical et surveillance fœtale | Échographie et imagerie | 16 | 7 | 0 | 0 | MISSING (sources disponibles, aucune règle) |
| EC-05 | Échocardiographie fœtale | Échographie et imagerie | 9 | 2 | 1 | 0 | règles/scores validés |
| EC-06 | Neurosonographie et IRM fœtales | Échographie et imagerie | 25 | 12 | 1 | 0 | règles/scores validés |
| EC-07 | Échographie gynécologique | Échographie et imagerie | 0 | 0 | 0 | 0 | MISSING (aucune source) |
| EC-08 | Imagerie pelvienne (IRM, scanner) en gynécologie-obstétrique | Échographie et imagerie | 72 | 0 | 1 | 0 | règles/scores validés |

Synthèse : MISSING (aucune source) : 3 ; MISSING (sources disponibles, aucune règle) : 14 ; règles/scores en attente de validation : 4 ; règles/scores validés : 148
