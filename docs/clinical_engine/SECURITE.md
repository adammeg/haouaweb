# Évaluation de sécurité et de conformité — moteur clinique (05/12/2026)

## Ce qui est en place

| Exigence | Mise en œuvre | Limite |
|---|---|---|
| Contrôle d'accès par rôle | `engine.ROLES` : `physician` (évaluer, accuser réception), `reviewer` (+ signer, métriques), `admin` (métriques seules) ; refus = `PermissionDenied` / HTTP 403 | le rôle HTTP est fixé au démarrage du serveur, pas authentifié : **pas d'authentification intégrée** |
| Moindre privilège | l'administrateur ne voit pas les évaluations ; la signature d'une règle passe par la CLI et laisse une trace git | — |
| Journal d'audit | JSONL ajout seul, horodaté UTC, empreinte de l'évaluation et du jeu de règles, accusés de réception | pas d'horodatage signé ni de stockage WORM |
| Minimisation / pseudonymisation | patient = HMAC-SHA256 (`HAWAEMD_AUDIT_KEY`) ; aucune valeur clinique, aucun texte libre, aucun nom de variable dans l'audit (test `test_audit_has_no_patient_data`) | sans clé configurée, pseudonyme éphémère (non rapprochable entre redémarrages) |
| Validation des entrées | types, listes, bornes techniques, unités acceptées, dates futures refusées, taille de requête ≤ 200 000 octets | — |
| Erreurs | 500 sans détail interne ; aucune donnée patiente dans les messages | — |
| Injection de prompt | le moteur n'exécute aucun texte : les règles sont du JSON validé, les documents de la base sont des données ; un texte LLM passe par `validate_narrative` | l'extraction LLM de données patientes n'existe pas encore (à concevoir avec le même principe) |
| Séparation données / instructions | seules les observations typées entrent dans le moteur | — |
| Journaux de débogage | aucun `print` de données patientes ; `log_message` du serveur silencieux | — |

## À faire avant tout usage réel

1. Authentification forte (SSO/OIDC) et TLS par un mandataire inverse ; rôle issu du jeton, pas de la configuration.
2. Chiffrement au repos de l'audit et de tout futur stockage ; sauvegarde et restauration testées.
3. ~~Restreindre `Access-Control-Allow-Origin`~~ : fait le 10/12/2026 pour `engine serve` (aucun en-tête CORS) ; jeton de
   service `HAWAEMD_ENGINE_TOKEN` exigé sur `/engine/*` (obligatoire avec `--strict`). La commande `serve` du RAG seul garde `*`.
4. Hébergement : en France, données de santé ⇒ hébergeur certifié HDS ; RGPD (base légale, AIPD, registre). En Tunisie
   (INPDP), autorisation préalable pour le traitement de données de santé. À confirmer selon la juridiction de
   déploiement.

## Qualification réglementaire (analyse préliminaire, non juridique)

Un logiciel qui traite des données d'une patiente pour fournir des informations destinées à une décision diagnostique
ou thérapeutique est, dans l'UE, un dispositif médical logiciel au sens du règlement (UE) 2017/745 (MDR) ; selon la
règle 11 de l'annexe VIII, il relève au minimum de la classe IIa, et de la classe IIb si une décision erronée peut
entraîner une détérioration grave de l'état de santé (cas des alertes d'urgence obstétricale). Conséquences : système de
management de la qualité (ISO 13485), cycle de vie logiciel (IEC 62304), gestion des risques (ISO 14971), aptitude à
l'utilisation (IEC 62366-1), évaluation clinique et organisme notifié. Le moteur actuel est un **prototype de
recherche** : il ne doit pas être utilisé pour une décision clinique réelle avant ces étapes. À faire confirmer par un
spécialiste des affaires réglementaires.
