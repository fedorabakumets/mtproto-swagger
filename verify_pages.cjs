/** @fileoverview Проверка схемы, статической навигации и оболочки опубликованного справочника. */
const { existsSync, readFileSync, readdirSync } = require('node:fs');
const { deepStrictEqual } = require('node:assert/strict');
const { Api, LAYER } = require('teleproto/tl');

const specification = JSON.parse(readFileSync('pages-dist/openapi-ru.json', 'utf8'));
if (specification['x-telegram-layer'] !== LAYER) {
  throw new Error('Слои OpenAPI и Teleproto различаются.');
}

const operations = Object.values(specification.paths).map(route => route.post);
for (const operation of operations) {
  const segments = operation.operationId.split('.');
  const name = segments.pop();
  const scope = segments.length ? Api[segments[0]] : Api;
  const request = scope?.[name[0].toUpperCase() + name.slice(1)];
  if (request?.classType !== 'request' ||
      (Number(operation['x-tl-id']) >>> 0) !== (request.CONSTRUCTOR_ID >>> 0)) {
    throw new Error('Метод не совпадает со схемой Teleproto: ' + operation.operationId);
  }
}
console.log('Проверено методов: ' + operations.length + '. Слой TL ' + LAYER + '.');

const base = 'https://fedorabakumets.github.io/mtproto-swagger/';
const languages = Object.keys(JSON.parse(readFileSync('locales/languages.json', 'utf8')));
const full = process.argv.includes('--full');
const tlFunctions = readFileSync('teleproto-layer.tl', 'utf8').split('---functions---')[1];
const allMethods = [...tlFunctions.matchAll(/^([A-Za-z][\w.]*)#[\da-f]+\b/gim)].map(match => match[1]);
const methods = full ? allMethods : ['users.getFullUser', 'messages.sendMessage', 'messages.forwardMessages'];
const siteAssets = ['prototype/prototype.css', 'prototype/prototype.js', 'prototype/localization.js', 'browser-telegram.js'];
const localeKeys = Object.keys(JSON.parse(readFileSync('locales/en-prototype.json', 'utf8'))).sort();
const searchLabels = new Map(languages.map(language => {
  let label = language === 'ru' ? 'Поиск методов' : 'Search methods';
  for (const suffix of ['ui', 'prototype']) {
    const file = 'locales/' + language + '-' + suffix + '.json';
    if (suffix === 'prototype') check(existsSync(file), file, 'нет словаря интерфейса');
    if (!existsSync(file)) continue;
    const dictionary = JSON.parse(readFileSync(file, 'utf8'));
    label = dictionary['Search methods'] || label;
    if (suffix === 'prototype') {
      check(existsSync('pages-dist/' + file), file, 'словарь отсутствует в сборке');
      deepStrictEqual(JSON.parse(readFileSync('pages-dist/' + file, 'utf8')), dictionary, file + ' отличается от исходника');
      deepStrictEqual(Object.keys(dictionary).sort(), localeKeys, file + ' содержит неполный набор подписей');
      check(Object.values(dictionary).every(value => typeof value === 'string' && value.trim()), file, 'пустой перевод');
      for (const [key, value] of Object.entries(dictionary)) {
        const variables = text => (text.match(/\{[a-zA-Z][\w]*\}/g) ?? []).sort();
        deepStrictEqual(variables(value), variables(key), file + ': нарушены подстановки в ' + key);
      }
    }
  }
  return [language, label];
}));

/** Сообщает имя страницы и конкретную нарушенную проверку. */
function check(ok, path, reason) {
  if (!ok) throw new Error((path || '/') + ' — ' + reason);
}

/** Читает обычные, пустые и булевы атрибуты сгенерированного тега независимо от их порядка. */
function attributes(tag) {
  const values = Object.create(null);
  for (const match of tag.matchAll(/\s+([\w:-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g)) {
    values[match[1].toLowerCase()] = match[2] ?? match[3] ?? match[4] ?? '';
  }
  return values;
}

/** Формирует адрес языковой главной: русский каталог находится в корне. */
function home(language) { return language === 'ru' ? '' : 'index-' + language + '.html'; }

/** Убирает экранирование HTML из сравниваемой с исходным словарём подписи. */
function unescapeLabel(text) {
  const entities = { amp: '&', lt: '<', gt: '>', quot: '"', '#x27': "'", '#39': "'" };
  return text.replace(/&(amp|lt|gt|quot|#x27|#39);/g, (_, key) => entities[key]);
}

/** Проверяет метатеги поиска, предпросмотра и все языковые альтернативы. */
function verifySeo(head, path, method) {
  const links = [...head.matchAll(/<link\b[^>]*>/gi)].map(m => attributes(m[0]));
  const metadata = new Map([...head.matchAll(/<meta\b[^>]*>/gi)].map(m => {
    const tag = attributes(m[0]);
    return [tag.property || tag.name, tag.content];
  }));
  const title = head.match(/<title>([^<]+)<\/title>/i)?.[1];
  const description = metadata.get('description');
  const canonical = base + path;
  check(links.filter(l => l.rel === 'canonical').length === 1 &&
    links.some(l => l.rel === 'canonical' && l.href === canonical), path, 'потерян canonical');
  check(title && description && metadata.get('og:title') === title && metadata.get('twitter:title') === title &&
    metadata.get('og:description') === description && metadata.get('twitter:description') === description &&
    metadata.get('og:url') === canonical && metadata.get('twitter:card'), path, 'не совпадают метаданные предпросмотра');
  if (method) check(title.includes(method) && description.includes(method), path, 'метаданные не называют метод');
  if (path === 'methods/') return;
  for (const language of languages) {
    const alternate = base + (path.startsWith('methods/') ? 'methods/' + language + '/' + (method ? method + '/' : '') : home(language));
    check(links.some(l => l.rel === 'alternate' && l.hreflang === language && l.href === alternate),
      path, 'потерян hreflang ' + language);
  }
}

/** Проверяет маршрутизацию, ресурсы, язык оболочки и работающие без JavaScript ссылки. */
function verifyPage(path, language, method = '', anchors = []) {
  const file = 'pages-dist/' + path + (path === '' || path.endsWith('/') ? 'index.html' : '');
  const html = readFileSync(file, 'utf8');
  const root = attributes(html.match(/<html\b[^>]*>/i)?.[0] ?? '');
  language ??= root.lang;
  check(languages.includes(language) && root.lang === language &&
    root.dir === (['ar', 'arz', 'ur'].includes(language) ? 'rtl' : 'ltr'), path, 'неверный язык или направление');
  check('data-production' in root && 'data-site-root' in root && new URL(root['data-site-root'] || '.', base + path).href === base &&
    root['data-method'] === method, path, 'повреждены атрибуты маршрута приложения');
  check(root['data-page'] === (method ? 'method' : path.startsWith('methods/') ? 'catalog' : 'about'),
    path, 'неверный режим страницы');
  check(!/<iframe\b/i.test(html) && !/<meta\b[^>]*\bnoindex\b/i.test(html), path, 'оболочка содержит iframe или noindex');
  const head = html.slice(0, html.indexOf('</head>'));
  const assets = new Set([...head.matchAll(/<(?:script|link)\b[^>]*>/gi)].map(match => {
    const tag = attributes(match[0]);
    if (tag.src || tag.rel === 'stylesheet') {
      const asset = new URL(tag.src || tag.href, base + path);
      return asset.origin + asset.pathname;
    }
  }));
  for (const asset of siteAssets) {
    check(assets.has(base + asset), path, 'не подключён ресурс ' + asset);
  }
  const selected = html.match(/<select\b[^>]*\bid=["']language-select["'][^>]*>([\s\S]*?)<\/select>/i);
  const choices = [...(selected?.[1] ?? '').matchAll(/<option\b[^>]*>/gi)].map(m => attributes(m[0]));
  const available = new Set(choices.map(choice => choice.value));
  check(choices.length === languages.length && languages.every(lang => available.has(lang)), path, 'неполный список языков');
  check(choices.filter(choice => 'selected' in choice).length === 1 &&
    choices.some(choice => choice.value === language && 'selected' in choice), path, 'не выбран язык интерфейса');
  const search = attributes(html.match(/<input\b[^>]*\bid=["']search["'][^>]*>/i)?.[0] ?? '');
  check(search.type === 'search' && search['aria-label'] && search.placeholder, path, 'нет доступного поиска методов');
  check(unescapeLabel(search['aria-label']) === searchLabels.get(language), path, 'поиск подписан на другом языке');
  verifySeo(head, path, method);
  const overview = html.match(/<main\b[^>]*\bid="method-loading"[^>]*>([\s\S]*?)<\/main>/i)?.[1];
  check((html.match(/<h1\b/gi) || []).length === 1 && overview && /<h1\b/i.test(overview) &&
    (!method || overview.includes('<code>' + method + '</code>')), path, 'первый экран должен содержать единственный h1 страницы');
  if (anchors.length) {
    const navigation = method ? overview : html;
    const present = new Set([...navigation.matchAll(/<a\b[^>]*>/gi)].map(m => attributes(m[0]).href).filter(Boolean)
      .map(href => new URL(href.replaceAll('&amp;', '&'), base + path).href));
    for (const target of anchors) check(present.has(base + target), path, 'нет статической ссылки на ' + target);
  }
}

const names = new Set(operations.map(op => op.operationId));
check(allMethods.length === operations.length && allMethods.every(name => names.has(name)), 'openapi-ru.json',
  'перечень методов отличается от исходного TL');
for (const asset of siteAssets) {
  check(existsSync('pages-dist/' + asset), asset, 'файл ресурса отсутствует');
}
verifyPage('methods/', undefined, '', languages.map(l => 'methods/' + l + '/'));
const sitemapUrls = new Set([base]);
for (const language of languages) {
  const directory = 'methods/' + language + '/';
  const targets = methods.map(name => directory + name + '/');
  verifyPage(home(language), language, '', targets);
  verifyPage(directory, language, '', targets);
  const folders = readdirSync('pages-dist/' + directory, { withFileTypes: true }).filter(item => item.isDirectory());
  check(folders.length === methods.length, directory, 'неверное число карточек');
  for (const name of methods) {
    const path = directory + name + '/';
    verifyPage(path, language, name, languages.map(other => 'methods/' + other + '/' + name + '/'));
    sitemapUrls.add(base + path);
  }
}
check(existsSync('pages-dist/sitemap.xml') === full, 'sitemap.xml', 'файл должен быть только в полной сборке');
if (full) {
  const urls = [...readFileSync('pages-dist/sitemap.xml', 'utf8').matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => m[1]);
  check(urls.length === sitemapUrls.size && urls.every(url => sitemapUrls.delete(url)),
    'sitemap.xml', 'список URL отличается от опубликованных карточек');
}
console.log('Проверено статических страниц методов: ' + methods.length * languages.length + '.');
