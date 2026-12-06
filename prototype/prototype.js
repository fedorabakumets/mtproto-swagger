/** @fileoverview Каталог, маршруты страниц, форма авторизации и вызов метода Telegram. */
const byId = id => document.getElementById(id);
const html = document.documentElement;
const production = html.hasAttribute('data-production');
const siteRoot = new URL(html.dataset.siteRoot || '../', location.href);
const route = new URLSearchParams(location.search);
const languagePicker = byId('language-select');
const supported = new Set(Array.from(languagePicker.options, option => option.value));
const pageKind = html.dataset.page;
const language = supported.has(route.get('lang')) ? route.get('lang') : (supported.has(html.lang) ? html.lang : 'ru');
const previewMethods = html.hasAttribute('data-preview-methods') ? new Set(html.dataset.previewMethods.split(/\s+/)) : null;

/** Возвращает метод из прежней ссылки Swagger вида #/раздел/метод. */
function legacyHashMethod() {
  if (!location.hash.startsWith('#/')) return '';
  try {
    return decodeURIComponent(location.hash.slice(2).split('/')[1] || '');
  } catch { return ''; }
}

const pageMethod = html.dataset.method || '';
const method = pageMethod || route.get('method') || route.get('embed') || legacyHashMethod() || (production ? '' : 'users.getFullUser');

/** Строит адрес обзорной страницы выбранного языка. */
function aboutUrl(locale) {
  return new URL(locale === 'ru' ? './' : 'index-' + encodeURIComponent(locale) + '.html', siteRoot).href;
}

/** Строит постоянную ссылку на каталог выбранного языка. */
function allMethodsUrl(locale) {
  return new URL('methods/' + encodeURIComponent(locale) + '/', siteRoot).href;
}

/** Строит адрес метода, включая динамический режим для страниц вне сокращённой сборки. */
function prototypeUrl(name, locale = language) {
  const query = new URLSearchParams({ method: name, lang: locale });
  if (!production) return './?' + query;
  if (!name) return pageKind === 'catalog' ? allMethodsUrl(locale) : aboutUrl(locale);
  if (previewMethods && !previewMethods.has(name)) return new URL('./?' + query, siteRoot).href;
  return new URL('methods/' + encodeURIComponent(locale) + '/' + encodeURIComponent(name) + '/', siteRoot).href;
}
const storageKey = 'mtproto-swagger:prototype-session';
const legacyStorageKey = 'mtproto-swagger:browser-session';
const request = byId('request');
const dialog = byId('authorization');
const form = byId('credentials');
let credentials = restoreCredentials();
let catalogMethodNames = new Set();
let catalogOpenBeforeSearch = null;
let exampleSchemas = {};
let currentResponseExamples = [];

/**
 * Проверяет API ID и, при наличии, пару учётных данных аккаунта.
 * @param {object} values - Данные подключения.
 * @returns {boolean} Допустима ли конфигурация доступа.
 */
function validCredentials(values) {
  if (!values || !/^[1-9][0-9]{0,9}$/.test(values.api_id) || Number(values.api_id) > 2147483647) return false;
  if (production && !values.api_hash && !values.session) return true;
  return /^[a-f0-9]{32}$/i.test(values.api_hash) &&
    typeof values.session === 'string' && Boolean(window.mtprotoBrowser?.normalizeSession(values.session));
}

/** Восстанавливает действующий сеанс вкладки, включая сохранённый в предыдущей версии сайта. */
function restoreCredentials() {
  for (const key of production ? [storageKey, legacyStorageKey] : [storageKey]) {
    try {
      const values = JSON.parse(sessionStorage.getItem(key));
      if (validCredentials(values)) return values;
    } catch { /* Некорректная запись не блокирует форму. */ }
  }
}

/** Форматирует ответ и отмечает, каким способом он получен. */
function showResult(title, value, status = '', error = false) {
  byId('result-type').hidden = true;
  byId('result-editor').hidden = false;
  document.querySelector('[data-copy=result]').hidden = false;
  const badge = byId('response-badge');
  badge.hidden = !status;
  badge.textContent = status;
  badge.classList.toggle('response-error', error);
  byId('result-title').textContent = title;
  const json = JSON.stringify(value, null, 2);
  colorizeJson(byId('result'), json);
  numberLines('result', json);
}

/** Отображает подключение и хранит сессию до закрытия вкладки. */
function updateAuth() {
  const header = document.querySelector('.top .auth');
  const action = prototypeText(credentials ? 'Settings' : 'Authorization');
  header.querySelector('.header-label').textContent = action;
  header.setAttribute('aria-label', action);
  header.title = action;
  byId('auth-status').textContent = prototypeText(credentials?.session ? 'Session connected' : credentials ? 'API ID set' : 'Session not connected');
  const connection = document.querySelector('.connection');
  connection.toggleAttribute('data-connected', Boolean(credentials));
  connection.querySelectorAll('p, button').forEach(element => { element.hidden = Boolean(credentials); });
  byId('disconnect').hidden = !credentials;
  try {
    if (credentials) sessionStorage.setItem(storageKey, JSON.stringify(credentials));
    else sessionStorage.removeItem(storageKey);
    if (production) sessionStorage.removeItem(legacyStorageKey);
  } catch { /* Форма работает и без хранилища. */ }
}

/** Показывает форму доступа, сохраняя введённый ранее идентификатор приложения. */
function openAuth() {
  byId('auth-title').textContent = prototypeText(credentials ? 'Connection settings' : 'Telegram authorization');
  form.querySelector('[type=submit]').textContent = prototypeText(credentials ? 'Save changes' : 'Connect');
  form.elements.namedItem('api_id').value = credentials?.api_id ?? '';
  dialog.showModal();
}

/**
 * Удаляет ключи подключения и их значения перед выводом ответа или ошибки.
 * @param {*} value - Данные, которые можно отобразить после очистки.
 * @param {string[]} secrets - Значения чувствительных полей текущего подключения.
 * @returns {*} Данные с заменёнными секретами.
 */
function redactResult(value, secrets) {
  if (typeof value === 'string') return secrets.reduce((result, secret) => result.replaceAll(secret, '[…]'), value);
  if (Array.isArray(value)) return value.map(item => redactResult(item, secrets));
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value).map(([name, item]) => [
      redactResult(name, secrets),
      /^(api_?hash|session(?:_?string)?|password|authorization|access_?token)$/i.test(name) ? '[…]' : redactResult(item, secrets),
    ]));
  }
  return value;
}

/** Фильтрует готовые ссылки каталога без замены групп и потери фокуса. */
function filterCatalog() {
  const query = byId('search').value.trim().toLocaleLowerCase(language);
  const catalog = byId('catalog');
  if (!catalogMethodNames.size) return;
  const entries = Array.from(catalog.querySelectorAll('details[data-group-label]'));
  if (query && !catalogOpenBeforeSearch) {
    catalogOpenBeforeSearch = new Set(entries.filter(group => group.open));
  }
  let found = false;
  for (const group of entries) {
    const category = group.dataset.groupLabel.toLocaleLowerCase(language);
    let count = 0;
    for (const link of group.querySelectorAll('[data-method-name]')) {
      const text = (link.dataset.methodName + ' ' + link.dataset.summary).toLocaleLowerCase(language);
      link.hidden = !category.includes(query) && !text.includes(query);
      if (!link.hidden) count++;
    }
    group.hidden = !count;
    if (query && count) group.open = true;
    if (!query && catalogOpenBeforeSearch) group.open = catalogOpenBeforeSearch.has(group);
    group.querySelector('summary small').textContent = count;
    found ||= Boolean(count);
  }
  if (!query) catalogOpenBeforeSearch = null;
  byId('catalog-status').textContent = found ? '' : prototypeText('No methods found.');
}

/** Подключает подготовленный HTML к существующим группам бокового меню. */
async function loadCatalog() {
  const catalog = byId('catalog');
  if (!catalog.querySelector('[data-method-name]')) {
    const template = document.createElement('template');
    template.innerHTML = await loadResource('catalog-' + language + '.html', 'text');
    const slots = new Map(Array.from(catalog.querySelectorAll('[data-group-label]'),
      group => [group.dataset.groupLabel, group]));
    if (slots.size) {
      for (const group of template.content.querySelectorAll('[data-group-label]')) {
        slots.get(group.dataset.groupLabel)?.append(...group.querySelectorAll('[data-method-name]'));
      }
    } else {
      catalog.replaceChildren(template.content);
      fillIconSlots(catalog);
    }
  }
  for (const link of catalog.querySelectorAll('[data-method-name]')) {
    const name = link.dataset.methodName;
    catalogMethodNames.add(name);
    link.href = prototypeUrl(name);
    if (name === method) {
      link.setAttribute('aria-current', 'page');
      link.closest('details').querySelector('summary').classList.add('current-group');
    }
  }
  for (const link of document.querySelectorAll('[data-catalog-method]')) {
    const name = link.dataset.catalogMethod;
    if (!catalogMethodNames.has(name)) continue;
    link.href = prototypeUrl(name);
    link.removeAttribute('target');
    link.removeAttribute('rel');
  }
  filterCatalog();
}

/** Загружает версионированный ресурс и при сбое повторяет запрос по сети. */
async function loadResource(path, format = 'json') {
  const url = new URL(path, siteRoot);
  const revision = document.querySelector('meta[name="catalog-revision"]')?.content;
  if (revision) url.searchParams.set('v', revision);
  for (let attempt = 0; attempt < 2; attempt++) {
    try {
      const cache = attempt ? 'reload' : revision ? 'force-cache' : 'no-cache';
      const response = await fetch(url, { cache });
      if (!response.ok) throw new Error(String(response.status));
      return await response[format]();
    } catch (error) {
      if (attempt || error.message === '404') throw error;
      await new Promise(resolve => setTimeout(resolve, 300));
    }
  }
}

/** Устанавливает язык до загрузки OpenAPI, чтобы ошибка сети его не сбрасывала. */
async function loadInterfaceLocale() {
  const embedded = byId('prototype-dictionary');
  try {
    const dictionary = embedded?.dataset.lang === language
      ? JSON.parse(embedded.textContent)
      : await loadResource('locales/' + language + '-prototype.json');
    prototypeApplyLocale(dictionary);
    updateAuth();
  } catch {
    // При недоступном словаре сохраняем уже отрисованные подписи страницы.
  }
}

/** Загружает спецификацию независимо от глубины текущего адреса. */
async function loadSpec() {
  /** Перенаправляет старые ссылки на страницу с готовым содержимым того же языка. */
  if (production && !method && supported.has(route.get('lang')) && language !== html.lang) {
    location.replace(prototypeUrl('', language));
    return;
  }
  await loadInterfaceLocale();
  const embedded = byId('method-bootstrap');
  if (embedded && language === html.lang) {
    const { operation, schemas } = JSON.parse(embedded.textContent);
    showMethod(operation, schemas);
    await loadCatalog();
    return;
  }
  await loadCatalog();
  if (!method) return;
  if (!catalogMethodNames.has(method)) throw new Error(prototypeText('Method is not in the catalog.'));
  if (production && (!pageMethod || language !== html.lang) && (!previewMethods || previewMethods.has(method))) {
    location.replace(prototypeUrl(method));
    return;
  }
  const spec = await loadResource('openapi-' + language + '.json').catch(() => {
    throw new Error(prototypeText('Specification is unavailable.'));
  });
  const operation = spec.paths['/catalog/' + method]?.post;
  if (!operation) throw new Error(prototypeText('Method is not in the catalog.'));
  showMethod(operation, spec.components?.schemas ?? {});
}

/** Показывает интерактивную карточку из подготовленных данных метода. */
function showMethod(operation, schemas) {
  exampleSchemas = schemas;
  const seoTitle = document.title;
  renderMethod(operation, exampleSchemas, language);
  if (production && document.title !== seoTitle) document.title = seoTitle;
  currentResponseExamples = responseExamples(operation, exampleSchemas);
  renderResponseExamples(currentResponseExamples);
  byId('example-note').hidden = method !== 'wallet.getUserAddresses';
  fillExample();
  showExampleResponse();
  byId('execute').disabled = false;
  renderRpcErrors(operation);
  byId('method-loading').hidden = true;
  byId('method-content').hidden = false;
  document.querySelector('.runner').hidden = false;
}

/** Проверяет тело запроса и выполняет вызов с подключённой сессией. */
async function execute() {
  let body;
  const activeCredentials = credentials;
  const secrets = [activeCredentials?.api_hash, activeCredentials?.session].filter(Boolean);
  try {
    body = byId('request-fields').hidden ? JSON.parse(request.value) : method === 'users.getFullUser' ? readUserFields() : readGenericFields();
    if (!body || typeof body !== 'object' || Array.isArray(body)) throw new Error(prototypeText('Request body must be a JSON object.'));
    for (const field of methodRequest().schema?.required ?? []) {
      if (!Object.hasOwn(body, field) || body[field] === null) throw new Error(prototypeText('Fill in {field}.', { field }));
    }
  } catch (error) {
    showResult(prototypeText('Check the request body'), redactResult({ error: error.message }, secrets));
    return;
  }
  if (!activeCredentials) {
    openAuth();
    return;
  }
  byId('execute').disabled = true;
  showResult(prototypeText('Running request'), { method });
  try {
    const data = await window.mtprotoBrowser.call(activeCredentials, method, body);
    if (activeCredentials === credentials) showResult(prototypeText('Telegram response'), redactResult(data, secrets), '✓ 200 OK');
  } catch (error) {
    if (activeCredentials !== credentials) return;
    const code = window.mtprotoBrowser.rpcCode(error);
    showResult(prototypeText(code === null ? 'Request failed' : 'Telegram error'), redactResult({ error: error.errorMessage ?? error.message }, secrets),
      code === null ? prototypeText('Error') : 'RPC ' + code, true);
  } finally {
    byId('execute').disabled = false;
  }
}

/** Показывает тип ответа отдельно от панели с JSON. */
function showResponseType() {
  byId('result-title').textContent = prototypeText('Response type');
  byId('response-badge').hidden = true;
  byId('result-editor').hidden = true;
  document.querySelector('[data-copy=result]').hidden = true;
  const type = byId('result-type');
  describeResultType(type, activeOperation?.['x-tl-result'], language);
  type.hidden = false;
}

/** Показывает пример структуры ответа метода. */
function showExampleResponse() {
  if (method !== 'users.getFullUser') {
    const response = activeOperation?.responses?.['200']?.content?.['application/json'];
    if (response?.example !== undefined) showResult(prototypeText('Example response'), response.example, '✓ 200 OK');
    else if (currentResponseExamples.length) {
      const example = currentResponseExamples.find(item => method === 'messages.sendMessage' && item.name === 'updateShortSentMessage')
        ?? currentResponseExamples[0];
      showResult(prototypeText('Example response structure'), example.value);
    } else showResponseType();
    return;
  }
  showResult(prototypeText('Example response'), {
    _: 'users.UserFull',
    full_user: { _: 'UserFull', id: '123456789', about: prototypeText('Example profile'), common_chats_count: 0 },
    chats: [],
    users: [{ _: 'User', id: '123456789', first_name: 'Анна' }],
  }, '✓ 200 OK');
}

/** Вставляет пример из OpenAPI или заполняет обязательные поля по схеме. */
function fillExample() {
  const schema = methodRequest();
  const example = schema.example ?? schemaExample(schema.schema, exampleSchemas) ?? {};
  if (method === 'messages.sendMessage' && example.random_id === '0') {
    const [high, low] = crypto.getRandomValues(new Uint32Array(2));
    const id = (BigInt(high & 0x7fffffff) << 32n) | BigInt(low);
    example.random_id = (id || 1n).toString();
  }
  request.value = JSON.stringify(example, null, 2);
  numberLines('request', request.value);
  if (!byId('request-fields').hidden) {
    if (method === 'users.getFullUser') displayUserFields(JSON.parse(request.value).id);
    else displayGenericFields(JSON.parse(request.value));
  }
}

/** Выводит номера строк рядом с редактором и ответом. */
function numberLines(id, value) {
  byId(id + '-lines').textContent = value.split('\n').map((_, index) => index + 1).join('\n');
}

/** Подсвечивает строки и числа JSON без вставки HTML из ответа. */
function colorizeJson(target, value) {
  target.replaceChildren();
  const tokens = /"[^"\\]*(?:\\.[^"\\]*)*"(:)?|\b(?:true|false|null|-?\d+(?:\.\d+)?)\b/g;
  let end = 0;
  for (const match of value.matchAll(tokens)) {
    target.append(value.slice(end, match.index));
    const token = document.createElement('span');
    token.className = match[1] ? 'json-key' : 'json-value';
    token.textContent = match[0];
    target.append(token);
    end = match.index + match[0].length;
  }
  target.append(value.slice(end));
}

request.addEventListener('input', () => numberLines('request', request.value));
for (const id of ['request', 'result']) {
  byId(id).addEventListener('scroll', () => { byId(id + '-lines').scrollTop = byId(id).scrollTop; });
}
document.querySelectorAll('[data-copy]').forEach(button => button.addEventListener('click', async () => {
  await navigator.clipboard.writeText(button.dataset.copy === 'method' ? method : byId('result').textContent);
  const label = button.getAttribute('aria-label');
  button.setAttribute('aria-label', prototypeText('Copied'));
  button.classList.add('copied');
  setTimeout(() => { button.setAttribute('aria-label', label); button.classList.remove('copied'); }, 1200);
}));

document.querySelectorAll('[data-panel]').forEach(button => button.addEventListener('click', () => {
  document.querySelectorAll('[data-panel]').forEach(tab => {
    const active = tab === button;
    tab.setAttribute('aria-pressed', String(active));
    byId(tab.dataset.panel).hidden = !active;
  });
}));
document.querySelectorAll('[data-auth]').forEach(button => button.addEventListener('click', openAuth));
byId('close-auth').addEventListener('click', () => dialog.close());
dialog.addEventListener('close', () => {
  form.reset();
  byId('auth-error').textContent = '';
});
byId('disconnect').addEventListener('click', () => {
  credentials = undefined;
  updateAuth();
  if (activeOperation) showExampleResponse();
  dialog.close();
});
form.addEventListener('submit', event => {
  event.preventDefault();
  const values = Object.fromEntries(new FormData(form));
  for (const name of Object.keys(values)) values[name] = values[name].trim();
  // Пустые секретные поля не стирают активную сессию при сохранении того же API ID.
  if (values.api_id === credentials?.api_id && !values.api_hash && !values.session) {
    dialog.close();
    return;
  }
  if (!validCredentials(values) || (credentials?.session && !values.session)) {
    byId('auth-error').textContent = prototypeText('Check the API ID, API hash and StringSession format.');
    return;
  }
  if (values.session) values.session = window.mtprotoBrowser.normalizeSession(values.session);
  credentials = values;
  updateAuth();
  dialog.close();
});
/** Открывает или закрывает каталог в мобильной компоновке. */
function setCatalogOpen(open) {
  byId('sidebar').toggleAttribute('data-open', open);
  byId('menu').setAttribute('aria-expanded', String(open));
  if (open) byId('search').focus();
}

byId('menu').addEventListener('click', () => setCatalogOpen(!byId('sidebar').hasAttribute('data-open')));
byId('search-shortcut').textContent = /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘ K' : 'Ctrl K';
document.addEventListener('keydown', event => {
  if (!(event.ctrlKey || event.metaKey) || event.altKey || event.shiftKey ||
      event.key.toLowerCase() !== 'k' || dialog.open) return;
  event.preventDefault();
  setCatalogOpen(true);
});
byId('search').addEventListener('input', filterCatalog);
byId('example').addEventListener('click', fillExample);
byId('execute').addEventListener('click', execute);
/** Сохраняет выбранный язык в навигации обеих версий общей оболочки. */
document.querySelector('.brand').href = aboutUrl(language);
byId('about-link').href = aboutUrl(language);
byId('all-methods-link').href = allMethodsUrl(language);
if (!production) document.title = method + ' · Telegram MTProto';
languagePicker.value = language;
languagePicker.addEventListener('change', () => location.assign(prototypeUrl(method, languagePicker.value)));
window.addEventListener('pageshow', () => { languagePicker.value = language; });
window.addEventListener('hashchange', () => {
  const name = legacyHashMethod();
  if (name && name !== method && catalogMethodNames.has(name)) location.replace(prototypeUrl(name));
});

byId('execute').disabled = true;
loadSpec().catch(error => {
  byId('catalog-status').textContent = error.message;
  const loading = byId('method-loading');
  loading.removeAttribute('aria-busy');
  if (method && !production) loading.replaceChildren(textNode('h1', method), textNode('p', error.message));
});
