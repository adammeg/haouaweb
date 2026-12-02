// Fichier généré par scripts/gen-col-arbres.mjs depuis le bundle clinique : ne pas modifier à la main.
// Source : CNGOF 2025, cytologie cervico-utérine anormale (consensus formalisé d'experts), 17 arbres.
export type EtapeCol = { texte: string; mois: number };
export type BrancheCol = { ragId: string; texte: string; etapes: EtapeCol[] };
export type ArbreCol = { numero: number; titre: string; figureRagId: string; figureTitre?: string; branches: BrancheCol[] };
export const ARBRES_COL: Record<number, ArbreCol> = {
 "1": {
  "numero": 1,
  "titre": "Cytologie ASC-US initiale avant 30 ans",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A01",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A01-01",
    "texte": "Arbre 1 – « Cytologie ASC-US initiale avant 30 ans » → « Test HPV » → si « Négatif » → « Test HPV à 5 ans [M60] ».",
    "etapes": [
     {
      "texte": "Test HPV à 5 ans [M60]",
      "mois": 60
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A01-02",
    "texte": "Arbre 1 – « Cytologie ASC-US initiale avant 30 ans » → « Test HPV » → si « Positif » → « Colposcopie, avec biopsie si anomalie » → « Voir Arbre 2 pour la CAT dans cette situation ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 1. Arbre 1 : Cytologie avec atypies des cellules malpighiennes de signification indéterminée (ASC-US), initiale avant 30 ans. Agrément des experts : 94 % (validité 9 (4–9), clarté 9 (3–"
 },
 "2": {
  "numero": 2,
  "titre": "Cytologie ASC-US reflexe sur test HPV+ après 30 ans",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A02",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A02-01",
    "texte": "Arbre 2 – « Cytologie ASC-US reflexe sur test HPV+ après 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Test HPV à 1 an [M12] » → si « HPV négatif » → « Test HPV à 5 ans [M72] ».",
    "etapes": [
     {
      "texte": "Test HPV à 1 an [M12]",
      "mois": 12
     },
     {
      "texte": "Test HPV à 5 ans [M72]",
      "mois": 72
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A02-02",
    "texte": "Arbre 2 – « Cytologie ASC-US reflexe sur test HPV+ après 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Test HPV à 1 an [M12] » → si « HPV positif » → « Colposcopie, avec biopsie si anomalie ».",
    "etapes": [
     {
      "texte": "Test HPV à 1 an [M12]",
      "mois": 12
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A02-03",
    "texte": "Arbre 2 – « Cytologie ASC-US reflexe sur test HPV+ après 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Lésion histologique » → « Conduite à tenir selon recommandations (Arbres 14 à 17) ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 2. Arbre 2 : Cytologie avec atypies des cellules malpighiennes de signification indéterminée (ASC-US), reflexe sur test HPV positif après 30 ans. Agrément des experts : 97 % (validité 9"
 },
 "3": {
  "numero": 3,
  "titre": "Cytologie LSIL initiale avant 30 ans",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A03",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A03-01",
    "texte": "Arbre 3 – « Cytologie LSIL initiale avant 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12] » → si « HPV négatif » → « Test HPV à 5 ans [M72] ».",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12]",
      "mois": 12
     },
     {
      "texte": "Test HPV à 5 ans [M72]",
      "mois": 72
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A03-02",
    "texte": "Arbre 3 – « Cytologie LSIL initiale avant 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12] » → si « Cytologie normale » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M24] ».",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12]",
      "mois": 12
     },
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M24]",
      "mois": 24
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A03-03",
    "texte": "Arbre 3 – « Cytologie LSIL initiale avant 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12] » → si « HPV positif ou cytologie anormale » → « Colposcopie, avec biopsie si anomalie ».",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12]",
      "mois": 12
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A03-04",
    "texte": "Arbre 3 – « Cytologie LSIL initiale avant 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Lésion histologique » → « Conduite à tenir selon recommandations (Arbres 14 à 17) ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A03-05",
    "texte": "Arbre 3 – « Cytologie LSIL initiale avant 30 ans » → option (flèche en pointillés) : « Option » → « Double immunomarquage p16INK4A/Ki67 réflexe » → si « Positif » → voir l'étape « Colposcopie, avec biopsie si anomalie » ci-dessus.",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A03-06",
    "texte": "Arbre 3 – « Cytologie LSIL initiale avant 30 ans » → option (flèche en pointillés) : « Option » → « Double immunomarquage p16INK4A/Ki67 réflexe » → si « Négatif » → voir l'étape « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12] » ci-dessus.",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12]",
      "mois": 12
     }
    ]
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 3. Arbre 3 : Cytologie avec lésion malpighienne intra-épithéliale de bas grade (LSIL), initiale avant 30 ans. Agrément des experts : 87 % (validité 9 (2–9), clarté 9 (2–9)). Arbre (chaq"
 },
 "4": {
  "numero": 4,
  "titre": "Cytologie LSIL reflexe sur test HPV+ après 30 ans",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A04",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A04-01",
    "texte": "Arbre 4 – « Cytologie LSIL reflexe sur test HPV+ après 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Test HPV à 1 an [M12] » → si « HPV négatif » → « Test HPV à 5 ans [M72] ».",
    "etapes": [
     {
      "texte": "Test HPV à 1 an [M12]",
      "mois": 12
     },
     {
      "texte": "Test HPV à 5 ans [M72]",
      "mois": 72
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A04-02",
    "texte": "Arbre 4 – « Cytologie LSIL reflexe sur test HPV+ après 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Test HPV à 1 an [M12] » → si « HPV positif » → « Colposcopie, avec biopsie si anomalie ».",
    "etapes": [
     {
      "texte": "Test HPV à 1 an [M12]",
      "mois": 12
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A04-03",
    "texte": "Arbre 4 – « Cytologie LSIL reflexe sur test HPV+ après 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Lésion histologique » → « Conduite à tenir selon recommandations (Arbres 14 à 17) ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 4. Arbre 4 : Cytologie avec lésion malpighienne intra-épithéliale de bas grade (LSIL), reflexe sur test HPV positif après 30 ans. Agrément des experts : 97 % (validité 9 (1–9), clarté 9"
 },
 "5": {
  "numero": 5,
  "titre": "Cytologie ASC-H initiale avant 30 ans",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A05",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A05-01",
    "texte": "Arbre 5 – « Cytologie ASC-H initiale avant 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12] » → si « HPV négatif » → « Test HPV à 3 ans [M48] ».",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12]",
      "mois": 12
     },
     {
      "texte": "Test HPV à 3 ans [M48]",
      "mois": 48
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A05-02",
    "texte": "Arbre 5 – « Cytologie ASC-H initiale avant 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12] » → si « Cytologie normale » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M24] ».",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12]",
      "mois": 12
     },
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M24]",
      "mois": 24
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A05-03",
    "texte": "Arbre 5 – « Cytologie ASC-H initiale avant 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12] » → si « HPV positif ou cytologie anormale » → « Colposcopie, avec biopsie si anomalie ».",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12]",
      "mois": 12
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A05-04",
    "texte": "Arbre 5 – « Cytologie ASC-H initiale avant 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Lésion histologique » → « Conduite à tenir selon recommandations (Arbres 14 à 17) ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A05-05",
    "texte": "Arbre 5 – « Cytologie ASC-H initiale avant 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie avec jonction non vue* » → « Voir Arbre 7 pour la conduite à tenir ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 5. Arbre 5 : Cytologie avec atypies malpighiennes ne permettant pas d'exclure une lésion intra-épithéliale de haut grade (ASC-H), initiale avant 30 ans. Agrément des experts : 89 % (val"
 },
 "6": {
  "numero": 6,
  "titre": "Cytologie ASC-H reflexe sur test HPV+ après 30 ans",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A06",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A06-01",
    "texte": "Arbre 6 – « Cytologie ASC-H reflexe sur test HPV+ après 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Test HPV à 1 an [M12] » → si « HPV négatif » → « Test HPV à 3 ans [M48] ».",
    "etapes": [
     {
      "texte": "Test HPV à 1 an [M12]",
      "mois": 12
     },
     {
      "texte": "Test HPV à 3 ans [M48]",
      "mois": 48
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A06-02",
    "texte": "Arbre 6 – « Cytologie ASC-H reflexe sur test HPV+ après 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue* » → « Test HPV à 1 an [M12] » → si « HPV positif » → « Colposcopie, avec biopsie si anomalie ».",
    "etapes": [
     {
      "texte": "Test HPV à 1 an [M12]",
      "mois": 12
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A06-03",
    "texte": "Arbre 6 – « Cytologie ASC-H reflexe sur test HPV+ après 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Lésion histologique » → « Conduite à tenir selon recommandations (Arbres 14 à 17) ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A06-04",
    "texte": "Arbre 6 – « Cytologie ASC-H reflexe sur test HPV+ après 30 ans » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie avec jonction non vue* » → « Voir Arbre 7 pour la conduite à tenir ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 6. Arbre 6 : Cytologie avec atypies malpighiennes ne permettant pas d'exclure une lésion intra-épithéliale de haut grade (ASC-H), reflexe sur test HPV positif après 30 ans. Agrément des"
 },
 "7": {
  "numero": 7,
  "titre": "Cytologie ASC-H initiale ou reflexe sur test HPV+",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A07",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A07-01",
    "texte": "Arbre 7 – « Cytologie ASC-H initiale ou reflexe sur test HPV+ » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie normale et jonction vue * » → « Voir Arbres 5 et 6 pour la conduite à tenir ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A07-02",
    "texte": "Arbre 7 – « Cytologie ASC-H initiale ou reflexe sur test HPV+ » → « Colposcopie, avec biopsie si anomalie » → si « Lésion histologique » → « Conduite à tenir selon recommandations (Arbres 14 à 17) ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A07-03",
    "texte": "Arbre 7 – « Cytologie ASC-H initiale ou reflexe sur test HPV+ » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie avec jonction non vue* » → « Colposcopie +/- curetage endocervical » → si « Résultats normaux » → « Test HPV à 6 mois [M6] » → si « Négatif » → « Test HPV à 3 ans [M42] ».",
    "etapes": [
     {
      "texte": "Test HPV à 6 mois [M6]",
      "mois": 6
     },
     {
      "texte": "Test HPV à 3 ans [M42]",
      "mois": 42
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A07-04",
    "texte": "Arbre 7 – « Cytologie ASC-H initiale ou reflexe sur test HPV+ » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie avec jonction non vue* » → « Colposcopie +/- curetage endocervical » → si « Résultats normaux » → « Test HPV à 6 mois [M6] » → si « Positif » → « Cytologie et colposcopie ** ».",
    "etapes": [
     {
      "texte": "Test HPV à 6 mois [M6]",
      "mois": 6
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A07-05",
    "texte": "Arbre 7 – « Cytologie ASC-H initiale ou reflexe sur test HPV+ » → « Colposcopie, avec biopsie si anomalie » → si « Colposcopie avec jonction non vue* » → « Colposcopie +/- curetage endocervical » → si « Au moins un résultat anormal » → « Conduite à tenir selon recommandations (Arbres 14 à 17) ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 7. Arbre 7 : Cytologie avec atypies malpighiennes ne permettant pas d'exclure une lésion intra-épithéliale de haut grade (ASC-H), initiale ou reflexe sur test HPV positif Agrément des e"
 },
 "8": {
  "numero": 8,
  "titre": "Cytologie AGC initiale avant 30 ans",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A08",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A08-01",
    "texte": "Arbre 8 – « Cytologie AGC initiale avant 30 ans » → « Test HPV » → si « Négatif » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 3 ans [M36] ».",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 3 ans [M36]",
      "mois": 36
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A08-02",
    "texte": "Arbre 8 – « Cytologie AGC initiale avant 30 ans » → « Test HPV » → si « Positif » → « Colposcopie et curetage endocervical » → si « Résultats normaux » → « Test HPV à 1 ans [M12] ».",
    "etapes": [
     {
      "texte": "Test HPV à 1 ans [M12]",
      "mois": 12
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A08-03",
    "texte": "Arbre 8 – « Cytologie AGC initiale avant 30 ans » → « Test HPV » → si « Positif » → « Colposcopie et curetage endocervical » → si « Au moins un résultat anormal » → « Conduite à tenir selon recommandations (Arbres 14 à 17) ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 8. Arbre 8 : Cytologie avec anomalie des cellules glandulaires (AGC), initiale avant 30 ans. Agrément des experts : 81 % (validité 9 (1–9), clarté 9 (2–9)). Arbre (chaque niveau d'inden"
 },
 "9": {
  "numero": 9,
  "titre": "Cytologie AGC reflexe sur test HPV+ après 30 ans",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A09",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A09-01",
    "texte": "Arbre 9 – « Cytologie AGC reflexe sur test HPV+ après 30 ans » → « Colposcopie et curetage endocervical » → si « Résultats normaux » → « Test HPV à 1 an [M12] » → si « HPV négatif » → « Test HPV à 3 ans [M48] ».",
    "etapes": [
     {
      "texte": "Test HPV à 1 an [M12]",
      "mois": 12
     },
     {
      "texte": "Test HPV à 3 ans [M48]",
      "mois": 48
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A09-02",
    "texte": "Arbre 9 – « Cytologie AGC reflexe sur test HPV+ après 30 ans » → « Colposcopie et curetage endocervical » → si « Résultats normaux » → « Test HPV à 1 an [M12] » → si « HPV positif » → « Colposcopie +/- curetage endocervical ».",
    "etapes": [
     {
      "texte": "Test HPV à 1 an [M12]",
      "mois": 12
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A09-03",
    "texte": "Arbre 9 – « Cytologie AGC reflexe sur test HPV+ après 30 ans » → « Colposcopie et curetage endocervical » → si « Au moins un résultat anormal » → « Conduite à tenir selon recommandations (Arbres 14 à 17) ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A09-04",
    "texte": "Arbre 9 – « Cytologie AGC reflexe sur test HPV+ après 30 ans » → si « Si > 45 ans » → « Exploration endo-utérine * ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 9. Arbre 9 : Cytologie avec anomalie des cellules glandulaires (AGC), reflexe sur test HPV positif après 30 ans. Agrément des experts : 87 % (validité 9 (3–9), clarté 8 (3–9)). Arbre (c"
 },
 "10": {
  "numero": 10,
  "titre": "Cytologie HSIL initiale ou reflexe sur test HPV+",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A10",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A10-01",
    "texte": "Arbre 10 – « Cytologie HSIL initiale ou reflexe sur test HPV+ » → « Colposcopie » → si « Colposcopie avec jonction vue* » → « Biopsie si anomalie » → « Conduite à tenir adaptée ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A10-02",
    "texte": "Arbre 10 – « Cytologie HSIL initiale ou reflexe sur test HPV+ » → « Colposcopie » → si « Colposcopie avec jonction non vue* » → « Colposcopie de contrôle et examen du vagin » → si « Jonction non vue et examen vaginal normal » → « Conisation diagnostique ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A10-03",
    "texte": "Arbre 10 – « Cytologie HSIL initiale ou reflexe sur test HPV+ » → « Colposcopie » → si « Colposcopie avec jonction non vue* » → « Colposcopie de contrôle et examen du vagin » → si « Autres situations » → « Conduite à tenir adaptée ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 10. Arbre 10 : Cytologie avec lésion malpighienne intra-épithéliale de haut grade (HSIL), initiale ou reflexe sur test HPV positif. Agrément des experts : 83 % (validité 9 (1–9), clarté"
 },
 "11": {
  "numero": 11,
  "titre": "Cytologie ASC-US ou LSIL initiale en cours de grossesse avant 30 ans",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A11",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A11-01",
    "texte": "Arbre 11 – « Cytologie ASC-US ou LSIL initiale en cours de grossesse avant 30 ans » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans 3 à 6 mois après l’accouchement [Post-partum ≈ M12] » → si « HPV négatif » → « Test HPV à 5 ans [M72] ».",
    "etapes": [
     {
      "texte": "Test HPV à 5 ans [M72]",
      "mois": 72
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A11-02",
    "texte": "Arbre 11 – « Cytologie ASC-US ou LSIL initiale en cours de grossesse avant 30 ans » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans 3 à 6 mois après l’accouchement [Post-partum ≈ M12] » → si « Cytologie normale » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M24] ».",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M24]",
      "mois": 24
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A11-03",
    "texte": "Arbre 11 – « Cytologie ASC-US ou LSIL initiale en cours de grossesse avant 30 ans » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans 3 à 6 mois après l’accouchement [Post-partum ≈ M12] » → si « HPV positif ou cytologie anormale » → « Colposcopie, avec biopsie si anomalie ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 11. Arbre 11 : Cytologie avec atypies des cellules malpighiennes de signification indéterminée (ASC-US) ou lésion malpighienne intra-épithéliale de bas grade (LSIL), Agrément des expert"
 },
 "12": {
  "numero": 12,
  "titre": "Cytologie ASC-US ou LSIL reflexe sur test HPV+ en cours de grossesse après 30 ans",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A12",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A12-01",
    "texte": "Arbre 12 – « Cytologie ASC-US ou LSIL reflexe sur test HPV+ en cours de grossesse après 30 ans » → « Test HPV 3 à 6 mois après l’accouchement [Post-partum ≈ M12] » → si « Négatif » → « Test HPV à 5 ans [M72] ».",
    "etapes": [
     {
      "texte": "Test HPV à 5 ans [M72]",
      "mois": 72
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A12-02",
    "texte": "Arbre 12 – « Cytologie ASC-US ou LSIL reflexe sur test HPV+ en cours de grossesse après 30 ans » → « Test HPV 3 à 6 mois après l’accouchement [Post-partum ≈ M12] » → si « Positif » → « Colposcopie, avec biopsie si anomalie ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 12. Arbre 12 : Cytologie avec atypies des cellules malpighiennes de signification indéterminée (ASC-US) ou lésion malpighienne intra-épithéliale de bas grade (LSIL), Agrément des expert"
 },
 "13": {
  "numero": 13,
  "titre": "Cytologie ASC-H, AGC ou HSIL initale ou reflexe sur test HPV+ en cours de grossesse",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A13",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A13-01",
    "texte": "Arbre 13 – « Cytologie ASC-H, AGC ou HSIL initale ou reflexe sur test HPV+ en cours de grossesse » → « Colposcopie » → si « Colposcopie normale, jonction vue ou non » → « Colposcopie 3 mois plus tard » → si « Pas de suspicion d’invasion » → « Colposcopie 3 mois après l’accouchement ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A13-02",
    "texte": "Arbre 13 – « Cytologie ASC-H, AGC ou HSIL initale ou reflexe sur test HPV+ en cours de grossesse » → « Colposcopie » → si « Colposcopie normale, jonction vue ou non » → « Colposcopie 3 mois plus tard » → si « Suspicion d’invasion * » → « RCP ** ou avis d’expert ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A13-03",
    "texte": "Arbre 13 – « Cytologie ASC-H, AGC ou HSIL initale ou reflexe sur test HPV+ en cours de grossesse » → « Colposcopie » → si « Colposcopie avec anomalie » → « Biopsie » → si « Lésion histologique » → voir l'étape « Colposcopie 3 mois plus tard » ci-dessus.",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A13-04",
    "texte": "Arbre 13 – « Cytologie ASC-H, AGC ou HSIL initale ou reflexe sur test HPV+ en cours de grossesse » → « Colposcopie » → si « Colposcopie avec anomalie » → « Biopsie » → si « Carcinome invasif » → voir l'étape « RCP ** ou avis d’expert » ci-dessus.",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 13. Arbre 13 : Cytologie avec atypies malpighiennes ne permettant pas d'exclure une lésion intra-épithéliale de haut grade (ASC-H), anomalie des cellules glandulaires Agrément des exper"
 },
 "14": {
  "numero": 14,
  "titre": "Cytologie ASC-US ou LSIL initiale ou reflexe sur test HPV+",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A14",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A14-01",
    "texte": "Arbre 14 – « Cytologie ASC-US ou LSIL initiale ou reflexe sur test HPV+ » → « Lésion histologique malpighienne intra-épithéliale de bas grade » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12] » → si « HPV négatif » → « Test HPV à 5 ans [M72] ».",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12]",
      "mois": 12
     },
     {
      "texte": "Test HPV à 5 ans [M72]",
      "mois": 72
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A14-02",
    "texte": "Arbre 14 – « Cytologie ASC-US ou LSIL initiale ou reflexe sur test HPV+ » → « Lésion histologique malpighienne intra-épithéliale de bas grade » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12] » → si « Cytologie normale » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M24] ».",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12]",
      "mois": 12
     },
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M24]",
      "mois": 24
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A14-03",
    "texte": "Arbre 14 – « Cytologie ASC-US ou LSIL initiale ou reflexe sur test HPV+ » → « Lésion histologique malpighienne intra-épithéliale de bas grade » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12] » → si « HPV positif ou cytologie anormale » → « Colposcopie, avec biopsie si anomalie » → si « ≤ bas grade* » → voir l'étape « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M24] » ci-dessus.",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12]",
      "mois": 12
     },
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M24]",
      "mois": 24
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A14-04",
    "texte": "Arbre 14 – « Cytologie ASC-US ou LSIL initiale ou reflexe sur test HPV+ » → « Lésion histologique malpighienne intra-épithéliale de bas grade » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12] » → si « HPV positif ou cytologie anormale » → « Colposcopie, avec biopsie si anomalie » → si « HSIL histo ou discordance ** » → « Conduite à tenir selon la lésion diagnostiquée ».",
    "etapes": [
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M12]",
      "mois": 12
     }
    ]
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 14. Arbre 14 : Lésions histologiques malpighiennes intra-épithéliales au maximum de bas grade, après cytologie initiale avec atypies des cellules malpighiennes de Agrément des experts :"
 },
 "15": {
  "numero": 15,
  "titre": "Cytologie ASC-H, AGC ou HSIL initiale ou reflexe sur test HPV+",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A15",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A15-01",
    "texte": "Arbre 15 – « Cytologie ASC-H, AGC ou HSIL initiale ou reflexe sur test HPV+ » → « Lésion histologique malpighienne intra-épithéliale ≤ bas grade et colposcopie avec jonction vue » → « Cytologie et colposcopie et examen du vagin à 6 mois [M6] » → si « Résultats normaux ou concordants » → « Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M18] ».",
    "etapes": [
     {
      "texte": "Cytologie et colposcopie et examen du vagin à 6 mois [M6]",
      "mois": 6
     },
     {
      "texte": "Cytologie si < 30 ans Test HPV si ≥ 30 ans à 1 an [M18]",
      "mois": 18
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A15-02",
    "texte": "Arbre 15 – « Cytologie ASC-H, AGC ou HSIL initiale ou reflexe sur test HPV+ » → « Lésion histologique malpighienne intra-épithéliale ≤ bas grade et colposcopie avec jonction vue » → « Cytologie et colposcopie et examen du vagin à 6 mois [M6] » → si « Lésion vaginale » → « Traitement de la lésion vaginale ».",
    "etapes": [
     {
      "texte": "Cytologie et colposcopie et examen du vagin à 6 mois [M6]",
      "mois": 6
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A15-03",
    "texte": "Arbre 15 – « Cytologie ASC-H, AGC ou HSIL initiale ou reflexe sur test HPV+ » → « Lésion histologique malpighienne intra-épithéliale ≤ bas grade et colposcopie avec jonction vue » → « Cytologie et colposcopie et examen du vagin à 6 mois [M6] » → si « Discordance cyto / histo persistante après relecture » → « Exérèse de la lésion cervicale ** ».",
    "etapes": [
     {
      "texte": "Cytologie et colposcopie et examen du vagin à 6 mois [M6]",
      "mois": 6
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A15-04",
    "texte": "Arbre 15 – « Cytologie ASC-H, AGC ou HSIL initiale ou reflexe sur test HPV+ » → « Lésion histologique malpighienne intra-épithéliale ≤ bas grade et colposcopie avec jonction non vue » → « Colposcopie +/- curetage endocervical » → si « ≤ bas grade * » → voir l'étape « Cytologie et colposcopie et examen du vagin à 6 mois [M6] » ci-dessus.",
    "etapes": [
     {
      "texte": "Cytologie et colposcopie et examen du vagin à 6 mois [M6]",
      "mois": 6
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A15-05",
    "texte": "Arbre 15 – « Cytologie ASC-H, AGC ou HSIL initiale ou reflexe sur test HPV+ » → « Lésion histologique malpighienne intra-épithéliale ≤ bas grade et colposcopie avec jonction non vue » → « Colposcopie +/- curetage endocervical » → si « Au moins un résultat > bas grade » → « Exérèse de la lésion cervicale ** ».",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 15. Arbre 15 : Lésions histologiques malpighiennes intra-épithéliales au maximum de bas grade, après cytologie initiale avec atypies malpighiennes ne permettant pas Agrément des experts"
 },
 "16": {
  "numero": 16,
  "titre": "Lésion histologique malpighienne intra-épithéliale de haut grade",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A16",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A16-01",
    "texte": "Arbre 16 – « Lésion histologique malpighienne intra-épithéliale de haut grade » → si « Colposcopie avec jonction vue » → « Electrorésection à l’anse diathermique sous colposcopie (adaptée à la zone jonctionnelle) » → si « Marges saines ou non saines Absence d’invasion » → « Test HPV à 6 mois [M6] ».",
    "etapes": [
     {
      "texte": "Test HPV à 6 mois [M6]",
      "mois": 6
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A16-02",
    "texte": "Arbre 16 – « Lésion histologique malpighienne intra-épithéliale de haut grade » → si « Colposcopie avec jonction vue » → « Electrorésection à l’anse diathermique sous colposcopie (adaptée à la zone jonctionnelle) » → si « Invasion » → « RCP ** ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A16-03",
    "texte": "Arbre 16 – « Lésion histologique malpighienne intra-épithéliale de haut grade » → si « Colposcopie avec jonction vue » → option (flèche en pointillés) : « OPTION * ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A16-04",
    "texte": "Arbre 16 – « Lésion histologique malpighienne intra-épithéliale de haut grade » → si « Colposcopie avec jonction non vue » → voir l'étape « Electrorésection à l’anse diathermique sous colposcopie (adaptée à la zone jonctionnelle) » ci-dessus.",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 16. Arbre 16 : Lésion histologique malpighienne intra-épithéliale de haut grade. Agrément des experts : 85 % (validité 9 (1–9), clarté 9 (1–9)). Arbre (chaque niveau d'indentation suit "
 },
 "17": {
  "numero": 17,
  "titre": "Adénocarcinome in situ (AIS)",
  "figureRagId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A17",
  "branches": [
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A17-01",
    "texte": "Arbre 17 – « Adénocarcinome in situ (AIS) » → « Diagnostic AIS pré-opératoire sur cytologie ou biopsie » → « Electrorésection à l’anse diathermique sous colposcopie Curetage endocervical » → « Diagnostic AIS histologique confirmé » → si « Marges saines * » → « Hystérectomie totale ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A17-02",
    "texte": "Arbre 17 – « Adénocarcinome in situ (AIS) » → « Diagnostic AIS pré-opératoire sur cytologie ou biopsie » → « Electrorésection à l’anse diathermique sous colposcopie Curetage endocervical » → « Diagnostic AIS histologique confirmé » → si « Marges saines * » → option (flèche en pointillés) : « Si la patiente, informée des risques de récidive : • A un projet parental • Souhaite privilégier un traitement conservateur • Accepte le principe d’une surveillance régulière » → « Test HPV à 6 mois [M6] ».",
    "etapes": [
     {
      "texte": "Test HPV à 6 mois [M6]",
      "mois": 6
     }
    ]
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A17-03",
    "texte": "Arbre 17 – « Adénocarcinome in situ (AIS) » → « Diagnostic AIS pré-opératoire sur cytologie ou biopsie » → « Electrorésection à l’anse diathermique sous colposcopie Curetage endocervical » → « Diagnostic AIS histologique confirmé » → si « Marges non saines et / ou curetage positif » → « Electrorésection à l’anse diathermique sous colposcopie Curetage endocervical ** » → si « Marges saines et curetage négatif » → voir l'étape « Hystérectomie totale » ci-dessus.",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A17-04",
    "texte": "Arbre 17 – « Adénocarcinome in situ (AIS) » → « Diagnostic AIS pré-opératoire sur cytologie ou biopsie » → « Electrorésection à l’anse diathermique sous colposcopie Curetage endocervical » → « Diagnostic AIS histologique confirmé » → si « Marges non saines et / ou curetage positif » → « Electrorésection à l’anse diathermique sous colposcopie Curetage endocervical ** » → si « Marges saines et curetage négatif » → option : voir « Si la patiente, informée des risques de récidive : • A un projet parental • Souhaite privilégier un traitement conservateur • Accepte le principe d’une surveillance régulière » ci-dessus.",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A17-05",
    "texte": "Arbre 17 – « Adénocarcinome in situ (AIS) » → « Diagnostic AIS pré-opératoire sur cytologie ou biopsie » → « Electrorésection à l’anse diathermique sous colposcopie Curetage endocervical » → « Diagnostic AIS histologique confirmé » → si « Marges non saines et / ou curetage positif » → « Electrorésection à l’anse diathermique sous colposcopie Curetage endocervical ** » → si « Marges non saines et / ou curetage positif » → « RCP *** ».",
    "etapes": []
   },
   {
    "ragId": "CNGOF-CFE-CYTOLOGIE-ANORMALE-2025-A17-06",
    "texte": "Arbre 17 – « Adénocarcinome in situ (AIS) » → « Diagnostic post-opératoire sur pièce d’exérèse réalisée pour une autre indication » → voir l'étape « Diagnostic AIS histologique confirmé » ci-dessus.",
    "etapes": []
   }
  ],
  "figureTitre": "CNGOF 2025 - Cytologie cervico-utérine anormale - Fig. 17. Arbre 17 : Adénocarcinome in situ confirmé par l'histologie. Agrément des experts : 85 % (validité 9 (1–9), clarté 9 (1–9)). Arbre (chaque niveau d'indentation suit une flèche ; [M1"
 }
};
