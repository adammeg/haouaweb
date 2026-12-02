import test from "node:test";
import assert from "node:assert/strict";

async function storeAvec(draft, history = []) {
  const { useHawaeStore } = await import("../src/stores/hawae-store.ts");
  useHawaeStore.setState({
    currentUserId: "u1",
    currentPatientId: "p1",
    draft,
    patientsByUser: { u1: { p1: draft } },
    historyByUser: { u1: { p1: history } },
  });
  return useHawaeStore;
}

test("terminer une consultation l'archive avec son diagnostic et ouvre une consultation vierge", async () => {
  const store = await storeAvec({ id: "p1", nom: "Test", prenom: "Fictif", specialite: "gyn", motif: "Douleurs pelviennes", allergies: "Pénicilline" });
  store.getState().cloturerConsultation({ statut: "diagnostic", texte: "  Endométriose probable  " });
  const s = store.getState();
  const [entree] = s.historyByUser.u1.p1;
  assert.equal(entree.motif, "Douleurs pelviennes");
  assert.equal(entree.cloture.statut, "diagnostic");
  assert.equal(entree.cloture.texte, "Endométriose probable");
  assert.ok(!Number.isNaN(Date.parse(entree.cloture.le)));
  assert.equal(s.draft.motif, "");
  assert.equal(s.draft.allergies, "Pénicilline");
});

test("une consultation sans motif est quand même archivée quand on la termine (attente de complément)", async () => {
  const ancienne = { id: "c0", date: "2026-11-01T10:00:00.000Z", specialite: "gyn", motif: "Contrôle", symptomes: "", data: { id: "p1" } };
  const store = await storeAvec({ id: "p1", nom: "Test", prenom: "Fictif", specialite: "gyn" }, [ancienne]);
  store.getState().cloturerConsultation({ statut: "attente", texte: "Échographie pelvienne et bilan hormonal J3" });
  const list = store.getState().historyByUser.u1.p1;
  assert.equal(list.length, 2);
  assert.equal(list[0].cloture.statut, "attente");
  assert.equal(list[0].cloture.texte, "Échographie pelvienne et bilan hormonal J3");
  assert.equal(list[1].id, "c0");
});

test("« Nouvelle consultation » reste sans conclusion et n'archive pas une consultation vide", async () => {
  const store = await storeAvec({ id: "p1", nom: "Test", prenom: "Fictif", specialite: "gyn" });
  store.getState().startNewConsultation();
  assert.equal(store.getState().historyByUser.u1.p1.length, 0);
});
