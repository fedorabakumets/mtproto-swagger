/** @fileoverview Векторные иконки навигации и действий прототипа. */
const iconPaths = {
  plane: 'M3 11l18-7-4 16-5-5-4 3 1-6 8-5-10 6z',
  github: 'M12 .75a11.25 11.25 0 0 0-3.56 21.93c.56.1.77-.24.77-.54v-2.1c-3.13.68-3.79-1.33-3.79-1.33-.51-1.3-1.25-1.65-1.25-1.65-1.02-.7.08-.68.08-.68 1.13.08 1.72 1.15 1.72 1.15 1 1.72 2.62 1.22 3.26.94.1-.73.39-1.22.71-1.5-2.5-.28-5.13-1.25-5.13-5.57 0-1.23.44-2.23 1.16-3.02-.12-.28-.5-1.43.11-2.98 0 0 .95-.3 3.1 1.15a10.75 10.75 0 0 1 5.64 0c2.15-1.46 3.1-1.15 3.1-1.15.61 1.55.23 2.7.11 2.98.72.79 1.16 1.79 1.16 3.02 0 4.33-2.64 5.28-5.15 5.56.4.35.76 1.03.76 2.08v3.1c0 .3.2.65.77.54A11.25 11.25 0 0 0 12 .75z',
  user: 'M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2zM16 7a4 4 0 1 0-8 0 4 4 0 0 0 8 0z',
  users: 'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2zM13 7a4 4 0 1 0-8 0 4 4 0 0 0 8 0zM17 4a4 4 0 0 1 0 7m5 10v-2a4 4 0 0 0-3-4',
  mail: 'M3 6h18v12H3zM3 6l9 7 9-7',
  chat: 'M21 11a8 8 0 0 1-8 8H5l1-3a8 8 0 1 1 15-5z',
  bell: 'M5 17h14l-2-4v-3a5 5 0 1 0-10 0v3zM10 20h4',
  photo: 'M3 5h18v14H3zM4 17l5-5 4 4 3-3 5 5M16 9h.01',
  card: 'M3 5h18v14H3zM3 10h18M7 15h4',
  clock: 'M22 12a10 10 0 1 0-20 0 10 10 0 0 0 20 0zM12 6v6l4 2',
  star: 'M12 3l3 6 6 1-4.5 4.5 1 6.5-5.5-3-5.5 3 1-6.5L3 10l6-1z',
  chart: 'M4 20v-5m6 5V9m6 11V5m5 15V2',
  phone: 'M7 3l4 4-2 3a13 13 0 0 0 5 5l3-2 4 4-2 4C11 22 2 13 3 5z',
  sticker: 'M20 13v-6a4 4 0 0 0-4-4H7a4 4 0 0 0-4 4v9a4 4 0 0 0 4 4h6zM13 20v-4a3 3 0 0 1 3-3h4M8 9h.01M15 9h.01M8 13q2 2 4 0',
  lock: 'M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3',
  info: 'M12 2l8 5v9l-8 6-8-6V7zM12 10v6m0-9h.01',
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  search: 'M16 10a6 6 0 1 1-12 0 6 6 0 0 1 12 0zm-2 4l6 6',
  book: 'M4 5h6l2 2 2-2h6v14h-6l-2 2-2-2H4zM12 7v14',
  copy: 'M8 8h12v12H8zM16 8V4H4v12h4',
  chevron: 'M9 6l6 6-6 6',
  tools: 'M14 6a5 5 0 0 0-6 6L3 17l4 4 5-5a5 5 0 0 0 6-6l-3 3-3-3z',
  contacts: 'M6 3h14v18H6zM3 7h3M3 12h3M3 17h3M15 9a2 2 0 1 0-4 0 2 2 0 0 0 4 0zm-5 7a3 3 0 0 1 6 0',
  refresh: 'M20 8a8 8 0 0 0-14-2L3 9m0-5v5h5m-4 7a8 8 0 0 0 14 2l3-3m0 5v-5h-5',
  file: 'M6 3h8l4 4v14H6zM14 3v5h4M9 13h6m-6 4h6',
  megaphone: 'M3 10h4l12-5v14L7 14H3zM7 14l2 6h3l-2-5M22 10v4',
  robot: 'M5 7h14v13H5zM12 7V3m-3 8h.01m6 0h.01M9 16h6M2 11v5m20-5v5',
  language: 'M3 5h10M8 3v2m3 0c0 4-3 7-7 9m1-7c1 3 3 5 6 6m1 7 4-10 4 10m-6-4h4',
  folder: 'M3 6h7l2 2h9v11H3z',
  list: 'M3 6h5l2 2h5v11H3zM15 10h6m-6 4h6m-6 4h6',
  diamond: 'M3 8l4-4h10l4 4-9 12zM3 8h18M7 4l5 16 5-16',
  pen: 'M5 19l1-5L17 3l4 4-11 11zM14 6l4 4M3 21h16',
  community: 'M5 5h14v11H9l-4 4zM9 9h6m-6 3h4',
  timer: 'M9 2h6m-3 0v3m0 4v5l3 2m5-2a8 8 0 1 1-16 0 8 8 0 0 1 16 0z',
  ton: 'M4 6h16l-8 14zM12 6v14',
  wallet: 'M4 6h15v13H4zM4 6l11-3v3m1 5h5v4h-5z',
  feed: 'M4 5h16v14H4zM7 8h4v4H7zm7 0h3m-3 4h3M7 16h10',
  play: 'M8 4l12 8-12 8z',
};
/** Иконки пространств имён TL, независимые от подписей локализованного каталога. */
const categoryIcons = {
  '': 'tools', auth: 'lock', account: 'user', users: 'users', contacts: 'contacts',
  messages: 'chat', updates: 'refresh', photos: 'photo', upload: 'file', help: 'info',
  channels: 'megaphone', bots: 'robot', payments: 'card', stickers: 'sticker',
  phone: 'phone', langpack: 'language', folders: 'folder', stats: 'chart',
  chatlists: 'list', stories: 'clock', premium: 'star', smsjobs: 'mail',
  fragment: 'diamond', aicompose: 'pen', communities: 'community',
  ephemeral: 'timer', toncenter: 'ton', wallet: 'wallet', feed: 'feed',
};

/** Создаёт SVG-иконку с именем из набора. */
function makeIcon(name) {
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  const path = document.createElementNS(ns, 'path');
  path.setAttribute('d', iconPaths[name] ?? iconPaths.grid);
  if (name === 'github') {
    path.setAttribute('fill', 'currentColor');
    path.setAttribute('stroke', 'none');
  }
  svg.append(path);
  return svg;
}

/** Заполняет зарезервированные места иконок в документе или фрагменте. */
function fillIconSlots(root) {
  root.querySelectorAll('[data-icon]:empty').forEach(node => node.append(makeIcon(node.dataset.icon)));
  root.querySelectorAll('[data-category-icon]:empty').forEach(node => {
    node.append(makeIcon(categoryIcons[node.dataset.categoryIcon]));
  });
}
fillIconSlots(document);
