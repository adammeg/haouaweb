import test from "node:test";
import assert from "node:assert/strict";
import { sansEmoji } from "../src/lib/ui/sans-emoji.ts";

test("leading decorative emoji is removed, the label itself is kept", () => {
  assert.equal(sansEmoji("💬 Motif"), "Motif");
  assert.equal(sansEmoji("🫀 Morpho T2"), "Morpho T2");
  assert.equal(sansEmoji("⚠️ Alerte"), "Alerte");
  assert.equal(sansEmoji("👨 Facteur ♂"), "Facteur ♂", "a symbol inside the label stays");
  assert.equal(sansEmoji("T1 / FMF"), "T1 / FMF");
  assert.equal(sansEmoji("βhCG"), "βhCG");
});
