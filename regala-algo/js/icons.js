// Iconos de línea (24×24, trazo 1.5). Minimalistas y propios.
const P = {
  story: '<path d="M4 5.5C6.5 4.5 9.5 4.5 12 6c2.5-1.5 5.5-1.5 8-.5V19c-2.5-1-5.5-1-8 .5-2.5-1.5-5.5-1.5-8-.5z"/><path d="M12 6v13.5"/>',
  photo: '<rect x="3.5" y="6" width="17" height="13" rx="2"/><path d="M8.5 6l1.2-2h4.6l1.2 2"/><circle cx="12" cy="12.5" r="3.5"/>',
  letter: '<rect x="3.5" y="5.5" width="17" height="13" rx="1.5"/><path d="M4 6.5l8 6 8-6"/>',
  experience: '<path d="M12 3.5v3M12 17.5v3M3.5 12h3M17.5 12h3M6 6l2 2M16 16l2 2M6 18l2-2M16 8l2-2"/><circle cx="12" cy="12" r="3"/>',
  advice: '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 00-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0012 3z"/>',
  video: '<rect x="3.5" y="6.5" width="12" height="11" rx="2"/><path d="M15.5 10.5l5-3v9l-5-3z"/>',
  audio: '<rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0013 0M12 17.5v3"/>',
  song: '<path d="M9 18V5.5l11-2V16"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
  poem: '<path d="M5 19.5c4-1 7-4 9-8l3-6.5-6.5 3c-4 2-7 5-8 9z"/><path d="M5 19.5L12 12.5"/>',
  drawing: '<path d="M4 20l1.2-4.2L16 5l3 3L8.2 18.8z"/><path d="M14 7l3 3"/>',
  recipe: '<path d="M4 11h16a8 8 0 01-16 0z"/><path d="M9 7.5c0-1.5 1-1.5 1-3M13 7.5c0-1.5 1-1.5 1-3"/>',
  childhood: '<path d="M12 21v-7"/><path d="M12 14c-4 0-6-3-6-6 3 0 6 2 6 6zM12 12c0-4 2-7 6-7 0 3-2 7-6 7z"/>',
  country: '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.5 3.5 5.5 3.5 8.5s-1 6-3.5 8.5c-2.5-2.5-3.5-5.5-3.5-8.5s1-6 3.5-8.5z"/>',
  hope: '<path d="M12 20s-7.5-4.5-7.5-10A4 4 0 0112 7.5 4 4 0 0119.5 10c0 5.5-7.5 10-7.5 10z"/>',
  reflection: '<path d="M19 14.5A7.5 7.5 0 019.5 5a7.5 7.5 0 109.5 9.5z"/>',
  // interfaz
  gift: '<rect x="3.5" y="8.5" width="17" height="4" rx="1"/><path d="M5 12.5v8h14v-8M12 8.5v12M12 8.5c-1.5-3-5-4-5-1.5S10.5 8.5 12 8.5zM12 8.5c1.5-3 5-4 5-1.5S13.5 8.5 12 8.5z"/>',
  globe: '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.5 3.5 5.5 3.5 8.5s-1 6-3.5 8.5c-2.5-2.5-3.5-5.5-3.5-8.5s1-6 3.5-8.5z"/>',
  open: '<path d="M4 10h16v10H4z"/><path d="M3 6.5l17-3 .7 3.5L3.7 10z"/><path d="M12 10v10"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  back: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
  close: '<path d="M6 6l12 12M18 6L6 18"/>',
  menu: '<path d="M4 8h16M4 16h16"/>',
  check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  heart: '<path d="M12 20s-7.5-4.5-7.5-10A4 4 0 0112 7.5 4 4 0 0119.5 10c0 5.5-7.5 10-7.5 10z"/>',
  bookmark: '<path d="M6.5 3.5h11v17L12 16.5l-5.5 4z"/>',
  flag: '<path d="M5.5 21V4M5.5 4.5h11l-2 4 2 4h-11"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  translate: '<path d="M3.5 5.5h9M8 3.5v2M5 5.5c1 4 3.5 6.5 6.5 7.5M11 5.5c-1 4-3.5 7-7 8.5"/><path d="M12.5 20.5l4-9 4 9M14 17.5h5"/>',
  lock: '<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8 10.5V8a4 4 0 018 0v2.5"/>',
  mic: '<rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0013 0M12 17.5v3"/>',
  user: '<circle cx="12" cy="8.5" r="4"/><path d="M4.5 20.5c1-4 4-6 7.5-6s6.5 2 7.5 6"/>',
};
export const icon = (name, cls = '') =>
  `<svg class="ico ${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${P[name] || ''}</svg>`;
export const CATEGORIES = ['story', 'photo', 'letter', 'experience', 'advice', 'video', 'audio', 'song', 'poem', 'drawing', 'recipe', 'childhood', 'country', 'hope', 'reflection'];
// Qué tipo de contenido sugiere cada categoría (todas permiten añadir de todo)
export const PRIMARY = { photo: 'photo', drawing: 'photo', country: 'photo', video: 'video', audio: 'audio', song: 'audio' };
