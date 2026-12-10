#!/usr/bin/env bash
# Synchronise le moteur clinique entre ses deux emplacements, dans les deux sens :
#   - dépôt hawaemd_rag (branche feat/kb-sources-scores-obstetrique) ;
#   - dossier moteur/ de l'application haouaweb (branche refonte/ui, sous-arbre git « squash »).
#
# Usage (Git Bash) :  bash scripts/sync_moteur.sh [--push]
#   --push : pousse ensuite refonte/ui sur origin (seulement si l'utilisateur l'a demandé).
# Variables facultatives : RAG_DIR, APP_DIR, RAG_BRANCH, APP_BRANCH.
#
# Principe : le dernier commit de hawaemd_rag importé dans moteur/ est lu dans le message du dernier commit « squash »
# (« git-subtree-split: <sha> ») ; c'est la base commune. 1) Les changements faits dans haouaweb/moteur/ depuis cette base
# sont fusionnés dans hawaemd_rag (commit dont l'arbre est moteur/, de parent la base). 2) hawaemd_rag est réimporté dans
# moteur/ (git subtree pull --squash) dans un arbre de travail temporaire, puis la branche de l'application avance en
# « fast-forward ». Les fichiers modifiés et non commités sont respectés : la synchro s'arrête si l'un d'eux est un fichier
# du moteur. En cas de conflit, la fusion reste ouverte dans le dépôt concerné : la résoudre, commiter, relancer.
set -euo pipefail

RAG_DIR="${RAG_DIR:-$HOME/OneDrive/Desktop/hawaemd/hawaemd_rag}"
APP_DIR="${APP_DIR:-$HOME/haouaweb}"
RAG_BRANCH="${RAG_BRANCH:-feat/kb-sources-scores-obstetrique}"
APP_BRANCH="${APP_BRANCH:-refonte/ui}"
PREFIX=moteur
PUSH=0
[ "${1:-}" = "--push" ] && PUSH=1

die() { echo "ARRÊT : $*" >&2; exit 1; }
rag() { git -C "$RAG_DIR" "$@"; }
app() { git -C "$APP_DIR" "$@"; }

[ "$(rag rev-parse --abbrev-ref HEAD)" = "$RAG_BRANCH" ] || die "hawaemd_rag n'est pas sur $RAG_BRANCH"
[ "$(app rev-parse --abbrev-ref HEAD)" = "$APP_BRANCH" ] || die "haouaweb n'est pas sur $APP_BRANCH"
for repo in "$RAG_DIR" "$APP_DIR"; do
  [ -e "$repo/.git/MERGE_HEAD" ] && die "fusion en cours dans $repo : la terminer d'abord"
done
# fichiers du moteur modifiés et non commités : on ne synchronise pas par-dessus un travail en cours
dirty_app=$(app status --porcelain -- "$PREFIX" | grep -v '^??' || true)
[ -z "$dirty_app" ] || die "fichiers de $PREFIX/ modifiés non commités dans haouaweb :
$dirty_app"

BASE=$(app log --grep="git-subtree-dir: $PREFIX\$" -1 --format=%B | sed -n 's/^git-subtree-split: *//p' | head -1)
[ -n "$BASE" ] || die "aucun import « squash » de $PREFIX/ trouvé dans haouaweb"
rag cat-file -e "$BASE^{commit}" 2>/dev/null || die "base $BASE absente de hawaemd_rag"
rag merge-base --is-ancestor "$BASE" HEAD || die "hawaemd_rag ne descend pas de la base $BASE"

# 1) haouaweb/moteur/ -> hawaemd_rag
rag fetch -q "$APP_DIR" "$APP_BRANCH"
APP_SHA=$(rag rev-parse FETCH_HEAD)
APP_TREE=$(rag rev-parse "FETCH_HEAD:$PREFIX")
if [ "$APP_TREE" != "$(rag rev-parse "$BASE^{tree}")" ]; then
  T=$(rag commit-tree "$APP_TREE" -p "$BASE" -m "Synchro : modifications faites dans haouaweb/$PREFIX/ ($APP_BRANCH ${APP_SHA:0:7})")
  if [ "$(rag rev-parse 'HEAD^{tree}')" = "$APP_TREE" ]; then
    echo "1) hawaemd_rag a déjà le contenu de $PREFIX/"
  else
    echo "1) fusion dans hawaemd_rag des changements de haouaweb/$PREFIX/"
    rag merge --no-edit -m "Synchro : fusion des modifications faites dans haouaweb/$PREFIX/ ($APP_BRANCH ${APP_SHA:0:7})" "$T" \
      || die "conflit dans hawaemd_rag : résoudre, commiter, puis relancer"
  fi
else
  echo "1) rien de neuf dans haouaweb/$PREFIX/"
fi

# 2) hawaemd_rag -> haouaweb/moteur/
RAG_HEAD=$(rag rev-parse HEAD)
if [ "$(rag rev-parse 'HEAD^{tree}')" = "$(app rev-parse "HEAD:$PREFIX")" ]; then
  echo "2) $PREFIX/ est déjà à jour"
else
  TMP=$(mktemp -d)
  app worktree add -q --detach "$TMP/wt" HEAD
  cleanup() { app worktree remove --force "$TMP/wt" >/dev/null 2>&1 || true; rm -rf "$TMP"; }
  trap cleanup EXIT
  echo "2) import de hawaemd_rag ${RAG_HEAD:0:7} dans $PREFIX/"
  git -C "$TMP/wt" subtree pull -q --prefix="$PREFIX" --squash "$RAG_DIR" "$RAG_BRANCH" \
    -m "Synchro : $PREFIX/ mis à jour depuis hawaemd_rag (${RAG_HEAD:0:7})" \
    || die "conflit lors de l'import dans $PREFIX/ (import annulé ; relancer après correction)"
  NEW=$(git -C "$TMP/wt" rev-parse HEAD)
  app merge -q --ff-only "$NEW" || die "impossible d'avancer $APP_BRANCH (fichiers modifiés en conflit ?)"
fi

# 3) contrôle : les deux copies sont identiques
[ "$(rag rev-parse 'HEAD^{tree}')" = "$(app rev-parse "HEAD:$PREFIX")" ] || die "les deux copies du moteur diffèrent encore"
echo "3) copies identiques : hawaemd_rag $(rag rev-parse --short HEAD) = haouaweb/$PREFIX/ ($(app rev-parse --short HEAD))"

if [ "$PUSH" = 1 ]; then
  app push origin "$APP_BRANCH"
fi
