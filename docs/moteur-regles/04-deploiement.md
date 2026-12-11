# Mise en production du moteur clinique Python

Guide d'installation sur l'hébergement de données de santé (HDS) qui porte déjà l'application Next.js (décision D1 :
même serveur, le moteur n'écoute que sur 127.0.0.1). Rédigé le 11/12/2026 ; fichiers fournis dans `deploy/systemd/`.

## 1. Prérequis

- Linux avec systemd, Node.js (version du projet) et Python 3.11 ou plus récent. Le moteur n'utilise que la
  bibliothèque standard de Python : aucune dépendance à installer (`pdfplumber` et `pypdf` ne servent qu'à reconstruire
  la base à partir des PDF, jamais en production).
- Mémoire : prévoir 2 Go pour le moteur (1,5 Go mesuré le 11/12/2026, base clinique chargée en mémoire).
- Le code de l'application, avec le dossier `moteur/` à jour (branche `refonte/ui`), dans `/opt/haouaweb`.
- Un utilisateur système sans droits (`hawae`) propriétaire de `/opt/haouaweb` et de `/var/lib/hawaemd`.

## 2. Secrets et variables

Générer deux secrets distincts, de 32 caractères au moins (par exemple `openssl rand -hex 32`) :

| Variable | Où | Rôle |
|---|---|---|
| `HAWAEMD_ENGINE_TOKEN` | `/etc/hawaemd/moteur.env` **et** `/etc/hawaemd/web.env` (même valeur) | jeton de service entre Next.js et le moteur ; le moteur refuse de démarrer en mode strict sans lui |
| `HAWAEMD_AUDIT_KEY` | `/etc/hawaemd/moteur.env` | clé de pseudonymisation des identifiants de patientes dans le journal d'audit |
| `HAWAEMD_ENGINE_URL` | `/etc/hawaemd/web.env` | `http://127.0.0.1:8766` |
| `HAWAEMD_ENGINE_TIMEOUT_MS` | `/etc/hawaemd/web.env` | facultatif (2000 par défaut) |
| `HAWAEMD_ENGINE_DISPLAY` | `/etc/hawaemd/web.env` | ne pas définir ; `off` = retour d'urgence au moteur TypeScript |
| `HAWAEMD_ENGINE_SHADOW` | `/etc/hawaemd/web.env` | ne pas définir pendant la période de mode fantôme ; `off` pour l'arrêter |

Les deux fichiers : propriétaire `root`, groupe `hawae`, `chmod 640`. Ne jamais les versionner. `web.env` contient aussi les
variables habituelles de l'application (`MONGODB_URI`, `AUTH_SECRET`…, voir `.env.example`).

## 3. Installation

```bash
sudo install -d -o hawae -g hawae -m 750 /var/lib/hawaemd          # journal d'audit : volume sauvegardé
sudo cp deploy/systemd/hawaemd-moteur.service deploy/systemd/hawaemd-web.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now hawaemd-moteur.service
sudo systemctl enable --now hawaemd-web.service                     # après `npm ci && npm run build`
```

Adapter dans les fichiers de service : chemins (`/opt/haouaweb`, `/usr/bin/node`, `/usr/bin/python3`) et utilisateur.

## 4. Vérification après chaque déploiement

```bash
cd /opt/haouaweb && sudo -u hawae env $(sudo cat /etc/hawaemd/web.env | xargs) npm run moteur:verifier
```

Le script (`scripts/moteur-verifier.mjs`, cas synthétique, aucune donnée de patiente) contrôle : moteur joignable, règles
chargées sans aucun refus, tables des scores conformes aux sources, mauvais jeton refusé (401), et une HTA sévère
synthétique qui produit l'urgence `OB-HTA-SEV-001`. Il affiche l'empreinte des règles (`ruleset_sha256`) : la noter dans le
registre des mises en production. Code de sortie 1 au premier échec : ne pas ouvrir l'accès aux médecins.

Le moteur met environ 36 s à démarrer ; pendant ce temps l'application affiche « Moteur clinique indisponible » et se
replie sur le moteur TypeScript (jamais de silence). Relancer la vérification une minute après le démarrage.

## 5. Exploitation

- **Journaux** : `journalctl -u hawaemd-moteur` et `-u hawaemd-web`. Le journal d'audit du moteur
  (`/var/lib/hawaemd/engine_audit.jsonl`) ne contient ni valeur clinique ni texte libre : identifiants de règles, empreintes
  et identifiant de patiente pseudonymisé. Il doit être sauvegardé avec les données de l'hébergement.
- **Redémarrage automatique** : `Restart=always` ; un moteur arrêté déclenche l'alerte « moteur indisponible » dans les
  dossiers et le repli sur le moteur TypeScript.
- **Retour arrière d'urgence** : `HAWAEMD_ENGINE_DISPLAY=off` dans `web.env` puis `systemctl restart hawaemd-web` : les
  règles affichées reviennent au moteur TypeScript, le mode fantôme continue.
- **Mise à jour des règles** : toute modification se fait dans `hawaemd_rag` ou `moteur/` selon la procédure de
  synchronisation (`moteur/CLAUDE.md`, section 0), avec signature du relecteur ; en mode strict, une règle non signée
  n'est pas chargée. Déployer, redémarrer `hawaemd-moteur`, relancer la vérification et noter la nouvelle empreinte.

## 6. Mode fantôme puis retrait du moteur TypeScript

Après la mise en production, laisser tourner le mode fantôme une à deux semaines sur les dossiers réels (console
d'administration, section « Mode fantôme »). Examiner chaque désaccord sur les règles critiques et élevées avec le
relecteur. Le retrait complet du moteur TypeScript (plan de branchement, phase 5) ne se fait qu'ensuite.

## 7. Hors du périmètre technique

Un logiciel qui propose une conduite à partir des données d'une patiente relève probablement de la réglementation des
dispositifs médicaux (Europe : règlement (UE) 2017/745 ; Tunisie : cadre national à vérifier). La démarche de conformité
(analyse de risques, évaluation clinique, documentation technique) est à conduire avec un spécialiste réglementaire avant
l'usage en soins courants.
