/** @fileoverview Перевод элементов карточки метода и подстановка аргументов в строки интерфейса. */
let prototypeDictionary = {};

/**
 * Возвращает перевод или исходную английскую строку.
 * @param {string} key - Исходная надпись.
 * @param {object} values - Значения именованных подстановок.
 * @returns {string} Подготовленная строка интерфейса.
 */
function prototypeText(key, values = {}) {
  const value = Object.hasOwn(prototypeDictionary, key) ? prototypeDictionary[key] : key;
  return value.replace(/\{([a-zA-Z][a-zA-Z_0-9]*)\}/g, (placeholder, name) =>
    Object.hasOwn(values, name) ? String(values[name]) : placeholder);
}

/**
 * Обновляет статические подписи, сохраняя иконки, ссылки и контролы.
 * @param {object} dictionary - Словарь выбранного языка.
 */
function prototypeApplyLocale(dictionary) {
  prototypeDictionary = dictionary ?? {};
  const labels = [
    ['#menu .header-label', 'Catalog'], ['.header-docs .docs-full', 'Telegram documentation', ' ↗'],
    ['.docs-short', 'Docs'], ['.auth .header-label', 'Authorization'], ['.side-links a:first-child', 'About'],
    ['.side-links a:last-child', 'All methods', ' '], ['.side-heading', 'API sections'],
    ['#catalog-status:not(:empty)', 'Loading catalog…'], ['#method-loading[aria-busy="true"] > p[role="status"]', 'Loading method…'],
    ['[data-panel="parameters"]', 'Parameters'], ['[data-panel="schema"]', 'Schema'],
    ['[data-panel="responses"], #responses > h2', 'Responses'], ['#parameters > h2', 'Request parameters'],
    ['#schema > h2', 'TL schema'], ['#runner-title', 'Try this method'],
    ['#auth-status', 'No session connected'], ['.connection p', 'Connect to Telegram to run the request with your session.'],
    ['.connection button', 'Sign in'], ['#mode-fields', 'Individual fields'],
    ['.editor-label label', 'Request body (JSON)'], ['#example', 'Example'],
    ['#example-note', 'Structure example from the schema. Replace the placeholder address before sending.'],
    ['label[for="user-kind"]', 'User', ' '], ['#request-fields > small:first-of-type', 'Select the user whose details you want to retrieve.'],
    ['#execute', 'Run request'], ['#result-title', 'Response example'],
    ['#auth-title', 'Telegram authorization'], ['#credentials > p:first-of-type', 'The session is stored in this tab. Requests are sent directly to Telegram.'],
    ['#credentials [type="submit"]', 'Connect'], ['#disconnect', 'Clear session'], ['#close-auth', 'Close'],
  ];
  for (const [selector, key, suffix = ''] of labels) {
    for (const element of document.querySelectorAll(selector)) {
      const child = Array.from(element.childNodes).find(node => node.nodeType === Node.TEXT_NODE && node.textContent.trim());
      if (child) child.textContent = prototypeText(key) + suffix;
      else element.append(prototypeText(key) + suffix);
    }
  }
  const attributes = [
    ['#menu', 'Catalog'], ['header nav', 'Resources'], ['.header-docs', 'Telegram documentation', 'title'],
    ['.auth', 'Authorization'], ['#language-select', 'Language'], ['#sidebar', 'Method catalog'],
    ['#search', 'Search methods'], ['#search', 'Search methods…', 'placeholder'], ['#catalog', 'API sections'],
    ['[data-copy="method"]', 'Copy method name'], ['#method-content .method-title a', 'Method documentation', 'title'],
    ['.tabs', 'Method sections'], ['#response-examples', 'Response structure examples'],
    ['#runner-divider', 'Request and response panel width'], ['#runner-divider', 'Drag or use arrow keys', 'title-only'],
    ['.request-modes', 'Input format'], ['[data-copy="result"]', 'Copy response'],
  ];
  for (const [selector, key, extra] of attributes) {
    const element = document.querySelector(selector);
    if (!element) continue;
    if (!extra || extra === 'title') element.setAttribute('aria-label', prototypeText(key));
    if (extra) element.setAttribute(extra === 'title-only' ? 'title' : extra, prototypeText(key));
  }
  const constructorLabels = [
    ['Current user', 'Refers to the current user.'],
    ['User to interact with', 'Identifies a user for further interaction.'],
    ['User from a message', 'Identifies a user with the min flag encountered in a specific chat message.'],
    ['Empty constructor', 'Empty constructor that does not identify a user.'],
  ];
  for (const [index, option] of Array.from(document.querySelectorAll('#user-kind option')).entries()) {
    const [label, description] = constructorLabels[index];
    option.textContent = option.value + ' — ' + prototypeText(label);
    option.dataset.description = prototypeText(description);
  }
}
