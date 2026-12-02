/**
 * Au démarrage du serveur Node, construit l'index de la base clinique en arrière-plan (environ 3 s), pour que la
 * première question à Hawae n'attende pas. Import conditionnel : absent du bundle edge (pas de système de fichiers).
 */
export async function register() {
  if (process.env.NEXT_RUNTIME === "nodejs") {
    const { getClinicalResponder } = await import("@/lib/rag/clinical/store");
    setTimeout(() => getClinicalResponder(), 0);
  }
}
