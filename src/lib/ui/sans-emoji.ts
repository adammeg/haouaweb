/** Emoji décoratif en tête d'un libellé (remplacé par une icône Lucide dans la refonte de l'interface). */
const EMOJI_EN_TETE = /^(?:[\p{Extended_Pictographic}☀-➿][️‍]?)+\s*/u;

export const sansEmoji = (s: string) => s.replace(EMOJI_EN_TETE, "");
