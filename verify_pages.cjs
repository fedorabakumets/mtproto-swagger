/** @fileoverview Проверка соответствия опубликованной схемы установленному Teleproto. */
const { readFileSync } = require('node:fs');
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

/** Проверяет объём статического справочника и наличие sitemap только в полной сборке. */
function verifyMethodPages() {
  const { existsSync, readdirSync } = require('node:fs');
  const languages = Object.keys(JSON.parse(readFileSync('locales/languages.json', 'utf8')));
  const full = process.argv.includes('--full');
  const expected = full ? operations.length : 3;
  for (const language of languages) {
    const folder = 'pages-dist/methods/' + language;
    const count = readdirSync(folder, { withFileTypes: true }).filter(item => item.isDirectory()).length;
    if (count !== expected || !existsSync(folder + '/users.getFullUser/index.html')) {
      throw new Error('Неполный статический справочник для языка ' + language);
    }
  }
  if (existsSync('pages-dist/sitemap.xml') !== full) {
    throw new Error('Sitemap должен присутствовать только в полной сборке.');
  }
  if (full) {
    const sitemap = readFileSync('pages-dist/sitemap.xml', 'utf8');
    const urls = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(match => match[1]);
    if (urls.length !== expected * languages.length + 1 || new Set(urls).size !== urls.length) {
      throw new Error('Sitemap должен содержать главную и все языковые карточки.');
    }
  }
  console.log('Проверено статических страниц методов: ' + expected * languages.length + '.');
}

verifyMethodPages();
