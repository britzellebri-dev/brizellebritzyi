// Detección de idioma local, sin servicios externos, para los 8 idiomas del proyecto.
// Japonés y chino se distinguen por el sistema de escritura; el resto, por palabras
// frecuentes y letras propias. Es una estimación: si la API de traducción está
// conectada, su detección tiene prioridad.

const WORDS = {
  es: 'el la los las de que y en un una por con para es no se lo mi me al del como pero más muy cuando yo tu su sus fue era está este esta todo nos hay también porque',
  en: 'the and of to a in is it you that was for on are with as i my his her they be at this have from or by but not we when what all there were your so',
  pt: 'o a os as de que e em um uma por com para é não se do da dos das no na meu minha mas mais muito quando eu você foi era está isso tudo também porque nós',
  fr: 'le la les de des que et en un une pour avec est ne pas se du au je tu il elle mon ma mes mais plus très quand nous vous était dans ce cette tout aussi parce',
  it: 'il lo la gli le di che e in un una per con è non si del della al mio mia ma più molto quando io tu era sono questo questa tutto anche perché noi ho',
  de: 'der die das und zu den von ist nicht ein eine mit sich auf für es ich du er sie wir mein meine aber mehr sehr wenn war dem des auch weil im',
};
const SETS = Object.fromEntries(Object.entries(WORDS).map(([k, v]) => [k, new Set(v.split(' '))]));
const LETTERS = { es: /[ñ¿¡]/g, pt: /[ãõç]/g, fr: /[èêëœ]|ç/g, de: /[äöüß]/g, it: /\b\w+[àòù]\b/g };

export function detectLanguage(text) {
  const s = (text || '').trim();
  if (s.length < 3) return null;
  const kana = (s.match(/[\u3040-\u30ff]/g) || []).length;
  const han = (s.match(/[\u4e00-\u9fff]/g) || []).length;
  if (kana > 0 && kana + han > s.length * 0.2) return 'ja';
  if (han > s.length * 0.2) return 'zh';

  const tokens = s.toLowerCase().match(/[\p{L}']+/gu) || [];
  if (!tokens.length) return null;
  const score = {};
  for (const [lang, set] of Object.entries(SETS)) {
    score[lang] = tokens.reduce((n, w) => n + (set.has(w) ? 1 : 0), 0);
    const m = s.toLowerCase().match(LETTERS[lang] || /$^/g);
    if (m) score[lang] += m.length * 1.5;
  }
  const [best, second] = Object.entries(score).sort((a, b) => b[1] - a[1]);
  if (!best || best[1] === 0) return null;
  if (second && best[1] === second[1]) return null; // empate: no lo afirmamos
  return best[0];
}
