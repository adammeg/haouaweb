# -*- coding: utf-8 -*-
"""Ingestion : les valeurs attendues ci-dessous sont recopiées du texte du PDF (pages indiquées)."""
import unittest
from collections import Counter

from common import parsed


class TestIngestion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = parsed()
        cls.by_id = {e["id"]: e for e in cls.p["pathologies"]}
        cls.soc = {s["acronym"]: s for s in cls.p["societies"]}

    def test_effectifs_declares_par_le_document(self):
        d = self.p["declared"]
        self.assertEqual(len(self.p["pathologies"]), 169)
        self.assertEqual((d["entries"], d["sections"], d["parts"]), (169, 22, 5))
        self.assertEqual(len(self.p["societies"]), 162)
        self.assertEqual((d["societies"], d["cover_societies"], d["cover_pathologies"]), (162, 162, 169))
        prio = Counter(e["priority"] for e in self.p["pathologies"])
        self.assertEqual((prio[1], prio[2], prio[3]), (66, 71, 32))
        self.assertEqual((d["priority_P1"], d["priority_P2"], d["priority_P3"]), (66, 71, 32))
        self.assertEqual(sum(1 for e in self.p["pathologies"] for x in e["documents"] if x["verified_2024_2026"]), 96)
        self.assertEqual(d["verified_documents"], 96)
        self.assertEqual({p["num"]: p["count"] for p in self.p["toc"]["parts"]}, {"1": 84, "2": 44, "3": 15, "4": 18, "5": 8})
        self.assertEqual((len(self.p["versions"]), len(self.p["metafields"]), len(self.p["transversal"]), len(self.p["notes"])),
                         (25, 18, 12, 42))

    def test_fiche_OB01_page_5(self):
        e = self.by_id["OB-01"]
        self.assertEqual(e["title"], "Consultation préconceptionnelle et prévention primaire")
        self.assertEqual(e["scope"], "acide folique, vaccins, médicaments, maladies chroniques, mode de vie")
        self.assertEqual(e["primary_sources"], ["HAS", "CNGOF"])
        self.assertEqual(e["complementary_sources"], ["ACOG", "NICE", "OMS"])
        self.assertEqual([d["text"] for d in e["documents"]], [
            "HAS – Suivi et orientation des femmes enceintes en fonction des situations à risque identifiées (2007, actualisations)",
            "ACOG CO 762 – Prepregnancy Counseling (2019)", "NICE NG201 – Antenatal care (2021)"])
        self.assertEqual((e["priority"], e["page"], e["section_code"], e["part_num"]), (2, 5, "OB-A", "1"))

    def test_fiche_OB17_renvoi_page_7(self):
        e = self.by_id["OB-17"]
        self.assertEqual(e["primary_sources"], ["ESGO", "FIGO"])
        self.assertEqual(e["complementary_sources"], [])
        self.assertEqual([d["text"] for d in e["documents"]], ["→ Fiche détaillée : voir ON-09 (Maladie trophoblastique gestationnelle)"])
        self.assertEqual((e["priority"], e["page"]), (1, 7))

    def test_fiche_OB20_page_8(self):
        e = self.by_id["OB-20"]
        self.assertEqual(e["title"], "Prééclampsie, éclampsie et HELLP syndrome")
        self.assertEqual(e["primary_sources"], ["ISSHP", "CNGOF", "SFAR", "FIGO"])
        self.assertEqual(e["complementary_sources"], ["ACOG", "NICE", "FMF", "OMS", "ISUOG"])
        self.assertEqual(len(e["documents"]), 6)
        self.assertEqual(e["documents"][0]["text"], "ISSHP – 2021 recommendations (Magee, 2022)")
        self.assertEqual(e["documents"][2]["text"], "FIGO – Initiative on pre-eclampsia : first-trimester screening and prevention (Poon, 2019)")
        self.assertEqual([d["verified_2024_2026"] for d in e["documents"]], [False] * 5 + [True])
        self.assertEqual((e["priority"], e["page"], e["section_code"]), (1, 8, "OB-D"))

    def test_fiche_OB21_sept_documents(self):
        e = self.by_id["OB-21"]
        self.assertEqual(len(e["documents"]), 7)
        self.assertEqual(e["documents"][0]["text"], "CNGOF – RPC Diabète et grossesse (2025)")
        self.assertTrue(e["documents"][0]["verified_2024_2026"])
        self.assertEqual(e["documents"][6]["text"],
                         "NICE NG3 – Diabetes in pregnancy (2015, actualisé 2020) ; ACOG PB 190 – Gestational Diabetes Mellitus (2018)")

    def test_fiche_EC02_sans_complementaire(self):
        e = self.by_id["EC-02"]
        self.assertEqual((e["primary_sources"], e["complementary_sources"]), (["ISUOG", "CFEF", "CTE"], []))
        self.assertEqual(len(e["documents"]), 3)
        self.assertEqual(e["documents"][1]["text"], "ISUOG – « 20 + 2 planes » : méthode d'examen et guide pratique pour 65 anomalies (2025)".replace("'", "\u2019"))
        self.assertEqual((e["page"], e["priority"]), (30, 1))

    def test_fiche_PM01_et_ON09(self):
        e = self.by_id["PM-01"]
        self.assertEqual(e["documents"][0]["text"], "OMS – Guideline for the prevention, diagnosis and treatment of infertility (28 novembre 2025 ; 40 recommandations)")
        self.assertEqual(e["page"], 27)
        o = self.by_id["ON-09"]
        self.assertEqual(o["primary_sources"], ["ESGO", "EOTTD", "GCIG", "ISSTD", "FIGO", "CNGOF"])
        self.assertEqual(o["complementary_sources"], ["ESMO", "RCOG"])
        self.assertEqual((len(o["documents"]), o["priority"], o["page"]), (5, 1, 25))

    def test_anomalies_marqueur_residuel(self):
        carets = [a for a in self.p["anomalies"] if a["kind"] == "residual_caret"]
        self.assertEqual(sorted((a["id"], a["page"]) for a in carets), [("GY-16", 19), ("GY-16", 19), ("PM-03", 27), ("PM-13", 28)])
        self.assertEqual(len(self.p["anomalies"]), 4)                  # aucune autre anomalie d'extraction
        d = self.by_id["GY-16"]["documents"]
        flagged = [x for x in d if x["anomaly"] == "residual_caret"]
        self.assertEqual(len(flagged), 2)
        self.assertIn("; ^RPC Douleurs", flagged[0]["text_raw"])        # le texte brut du PDF est conservé
        self.assertNotIn("^", flagged[0]["text"])                       # le texte exploité est nettoyé
        self.assertTrue(all(x["verified_2024_2026"] for x in flagged))

    def test_glossaire(self):
        s = self.soc["ESHRE"]
        self.assertEqual((s["name"], s["scope"], s["page"]), ("European Society of Human Reproduction and Embryology", "EU", 39))
        self.assertIn("Guidelines et good practice recommendations", s["usage"])
        self.assertEqual(self.soc["Soc. fr. dermatologie"]["name"], "Société française de dermatologie")
        self.assertEqual(self.soc["ENCMM"]["name"], "Enquête nationale confidentielle sur les morts maternelles (Santé publique France/Inserm)")
        self.assertEqual(self.soc["MSP-TN"]["scope"], "TN")
        self.assertEqual(self.soc["SOGC"]["scope"], "CA")
        self.assertEqual(Counter(s["scope"] for s in self.p["societies"])["TN"], 3)

    def test_annexe_A(self):
        v = self.p["versions"]
        self.assertEqual((v[0]["theme"], v[0]["old_reference"], v[0]["status"]),
                         ("Stimulation ovarienne FIV/ICSI", "ESHRE – Ovarian stimulation (2019)", "Vérifié"))
        self.assertEqual(v[0]["preferred_reference"], "ESHRE – Ovarian stimulation for IVF/ICSI, update 2025 (publiée en octobre 2025)")
        self.assertEqual((v[-1]["theme"], v[-1]["status"]), ("Hémorragie du post-partum (OMS)", "À reconfirmer"))
        self.assertEqual(Counter(x["status"] for x in v), {"Vérifié": 21, "À reconfirmer": 4})

    def test_sections_et_sommaire(self):
        toc = {s["code"]: s for s in self.p["toc"]["sections"]}
        self.assertEqual(len(toc), 22)
        self.assertEqual((toc["OB-D"]["count"], toc["OB-D"]["page"]), (21, 7))
        self.assertEqual(toc["OB-F"]["title"], "Placenta, croissance fœtale, liquide amniotique, grossesses multiples")
        self.assertEqual(toc["ON-B"]["pivots"], ["INCa", "SFSPM", "ESMO", "ACR"])

    def test_notes_cles(self):
        texts = " ".join(n["text"] for n in self.p["notes"])
        self.assertIn("Ce document ne contient aucune recommandation clinique", texts)
        self.assertIn("P1 Cœur de base", texts)
        heads = {n["heading"] for n in self.p["notes"]}
        self.assertIn("Objet", heads)


if __name__ == "__main__":
    unittest.main()
