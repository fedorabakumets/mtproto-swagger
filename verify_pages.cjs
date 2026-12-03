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
