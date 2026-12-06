/** @fileoverview Отрисовка произвольного метода по локальной спецификации OpenAPI. */
let activeOperation;

/** Возвращает содержимое JSON тела запроса. */
function methodRequest(operation = activeOperation) {
  return operation?.requestBody?.content?.['application/json'] ?? {};
}

/** Создаёт текстовый элемент без интерпретации содержимого схемы как HTML. */
function textNode(tag, value) {
  const node = document.createElement(tag);
  node.textContent = value;
  return node;
}

/** Убирает разметку Markdown из коротких подписей. */
function plainText(value = '') {
  return value.replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/[*`]/g, '');
}

/** Возвращает русское название раздела там, где схема содержит имя пространства TL. */
function categoryLabel(tag, language) {
  const russian = {
    aicompose: 'ИИ-редактор',
    'сочинять': 'ИИ-редактор',
    communities: 'Сообщества',
    ephemeral: 'Временные сообщения',
    toncenter: 'TON Center',
    wallet: 'Кошелёк',
    feed: 'Лента',
  };
  return language === 'ru' && Object.hasOwn(russian, tag) ? russian[tag] : tag;
}

/** Показывает конкретный тип или объясняет зависимость результата от вложенного запроса. */
function describeResultType(element, type) {
  if (type === 'X') {
    element.textContent = prototypeText('The response type is determined by the method passed in query.');
  } else {
    element.replaceChildren(textNode('code', type || '—'));
  }
}

/** Показывает поля запроса, конструкторы и тип результата. */
function renderMethod(operation, schemas, language) {
  activeOperation = operation;
  const profile = operation.operationId === 'users.getFullUser' && language === 'ru';
  document.documentElement.lang = language;
  const content = document.getElementById('method-content');
  const category = categoryLabel(operation.tags[0], language);
  content.querySelector('.crumb').textContent = category + ' › ' + operation.operationId;
  content.querySelector('.method-title code').textContent = operation.operationId;
  content.querySelector(':scope > h2').textContent = plainText(operation.summary);
  content.querySelector('.lead').textContent = plainText(operation.description.split('\n\n')[0]);
  const chips = content.querySelector('.chips');
  chips.firstElementChild.textContent = category;
  chips.children[1].textContent = 'TL: ' + operation.operationId;
  const audience = { both: 'Available to users and bots', user: 'Users only', bot: 'Bots only' };
  const audienceKey = audience[operation['x-telegram-audience']];
  chips.children[2].textContent = audienceKey ? prototypeText(audienceKey) : '';
  chips.children[2].hidden = !chips.children[2].textContent;
  const docs = operation.externalDocs?.url;
  document.querySelector('.header-docs').href = docs || 'https://core.telegram.org/methods';
  const methodDocs = content.querySelector('.method-title a');
  methodDocs.hidden = !docs;
  if (docs) methodDocs.href = docs;
  const docsNote = content.querySelector('#method-docs-note');
  docsNote.textContent = operation['x-telegram-docs-note'] ?? '';
  docsNote.hidden = !docsNote.textContent;
  const schema = methodRequest().schema ?? {};
  const fields = Object.entries(schema.properties ?? {});
  const result = operation['x-tl-result'] ?? '';
  content.querySelector('#schema pre').textContent = [
    operation.operationId, ...fields.map(([name, field]) => name + ':' + (field['x-tl-flag'] ?? field['x-tl-type'] ?? field.type)), '=', result,
  ].join(' ');
  describeResultType(content.querySelector('#responses p'), result);
  const original = content.querySelector('#parameters > .parameter');
  original.hidden = !profile;
  document.getElementById('input-user').hidden = !profile;
  document.getElementById('dynamic-parameters').replaceChildren();
  if (!profile) renderParameters(fields, new Set(schema.required), schemas);
}

/** Возвращает описание поля, если оно сообщает что-то кроме его типа. */
function parameterDescription(field) {
  const description = plainText(field.description);
  return /^(Значение типа TL |Тип TL: |Value of TL type |TL type: )/i.test(description) ? '' : field.description ?? '';
}

/** Восстанавливает ссылки из Markdown и направляет известные методы в каталог. */
function appendParameterDescription(element, description) {
  let end = 0;
  for (const match of description.matchAll(/\[([^\]]+)\]\((https:\/\/[^\s)]+)\)/g)) {
    element.append(plainText(description.slice(end, match.index)));
    const url = new URL(match[2]);
    const isTelegramDocs = url.origin === 'https://core.telegram.org';
    if (isTelegramDocs) url.pathname = url.pathname.replace(/\.md$/, '');
    const methodName = isTelegramDocs && !url.search && !url.hash
      ? url.pathname.match(/^\/method\/([\w.]+)\/?$/)?.[1]
      : undefined;
    const link = textNode('a', match[1]);
    if (methodName) link.dataset.catalogMethod = methodName;
    if (catalogMethodNames.has(methodName)) {
      link.href = prototypeUrl(methodName);
    } else {
      link.href = url.href;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
    }
    element.append(link);
    end = match.index + match[0].length;
  }
  element.append(plainText(description.slice(end)));
}

/** Создаёт таблицу с семантическими заголовками колонок. */
function schemaTable(labels, className) {
  const table = document.createElement('table');
  table.className = className;
  table.createTHead().insertRow().append(...labels.map(label => {
    const heading = textNode('th', label);
    heading.scope = 'col';
    return heading;
  }));
  return table;
}

/** Создаёт таблицу параметров и один блок на каждый тип с конструкторами. */
function renderParameters(fields, required, schemas) {
  const container = document.getElementById('dynamic-parameters');
  if (!fields.length) {
    container.append(textNode('p', prototypeText('This method has no parameters.')));
    return;
  }
  const showDescriptions = fields.some(([, field]) => parameterDescription(field));
  const labels = ['Parameter', 'Type', 'Required'].map(label => prototypeText(label));
  if (showDescriptions) labels.push(prototypeText('Description'));
  const table = schemaTable(labels, 'api-parameters' + (showDescriptions ? ' has-descriptions' : ''));
  const body = table.createTBody();
  for (const [name, field] of fields) {
    const row = body.insertRow();
    row.insertCell().append(textNode('code', name));
    row.insertCell().append(textNode('code', field['x-tl-type'] ?? field.type));
    row.insertCell().textContent = prototypeText(required.has(name) ? 'Yes' : 'No');
    if (showDescriptions) appendParameterDescription(row.insertCell(), parameterDescription(field) || '—');
    Array.from(row.cells).forEach((cell, index) => { cell.dataset.label = labels[index]; });
  }
  container.append(table);
  const types = new Map();
  for (const [, field] of fields) {
    let schema = field;
    while (schema.items) schema = schema.items;
    const name = schema['x-tl-type'];
    if (name && schema.oneOf?.length) types.set(name, schema.oneOf);
  }
  for (const [name, variants] of types) {
    const detail = document.createElement('details');
    detail.append(textNode('summary', prototypeText('Type: {name}', { name })));
    if (name === 'InputUser' && document.documentElement.lang === 'ru') {
      detail.append(document.querySelector('#input-user table').cloneNode(true));
    } else {
      const constructors = schemaTable(['Constructor', 'Fields', 'Description'].map(label => prototypeText(label)), 'constructors');
      const constructorBody = constructors.createTBody();
      for (const variant of variants) {
        const constructor = variant.$ref.split('/').pop();
        const schema = schemas[constructor];
        if (!schema) continue;
        const row = constructorBody.insertRow();
        const name = textNode('code', constructor);
        const nameCell = row.insertCell();
        if (schema.externalDocs?.url) {
          const link = document.createElement('a');
          link.href = schema.externalDocs.url;
          link.target = '_blank';
          link.rel = 'noopener noreferrer';
          link.append(name);
          nameCell.append(link);
        } else nameCell.append(name);
        const cell = row.insertCell();
        for (const [key, value] of Object.entries(schema.properties ?? {})) {
          if (key === '_') continue;
          const field = document.createElement('div');
          field.append(textNode('code', key + ': ' + (value['x-tl-type'] ?? value.type)));
          if (value['x-telegram-field-docs']) {
            const hint = document.createElement('small');
            appendParameterDescription(hint, value.description);
            field.append(hint);
          }
          cell.append(field);
        }
        if (!cell.childNodes.length) cell.textContent = '—';
        appendParameterDescription(row.insertCell(), schema.description || '—');
      }
      detail.append(constructors);
    }
    container.append(detail);
  }
}


/** Показывает документированные ошибки с кодом RPC и кликабельными ссылками. */
function renderRpcErrors(operation) {
  const container = document.getElementById('rpc-errors');
  const lines = (operation.responses.default?.description ?? '').split('\n');
  const entries = lines.map(line => line.match(/^-\s+(?:(\d{3})\s*·\s*)?[`]?([A-Z][A-Z0-9_%]*[a-z]?)[`]?\s*[—–-]\s*(.+)$/)).filter(Boolean);
  if (!entries.length) return;
  const list = document.createElement('ul');
  for (const [, code, name, description] of entries) {
    const row = document.createElement('li');
    const heading = document.createElement('div');
    heading.className = 'rpc-error-label';
    if (code) {
      const badge = textNode('span', code);
      badge.className = 'rpc-error-code';
      heading.append(badge);
    }
    heading.append(textNode('code', name));
    const text = document.createElement('p');
    appendParameterDescription(text, description.replace('КонструкторchatAdminRights', 'Конструктор chatAdminRights'));
    row.append(heading, text);
    list.append(row);
  }
  container.append(textNode('h3', prototypeText('MTProto (RPC) errors')), list);
  container.hidden = false;
}
