/** @fileoverview Генерация структурных примеров запросов и ответов из OpenAPI. */

/**
 * Возвращает именованные примеры успешного ответа по каждому верхнеуровневому варианту.
 * @param {object} operation - Операция OpenAPI.
 * @param {object} components - Схемы конструкторов TL.
 * @returns {Array} Примеры для вкладки ответов.
 */
function responseExamples(operation, components) {
  const response = operation.responses?.['200']?.content?.['application/json'];
  const schema = response?.schema;
  if (response?.example !== undefined) return [{ name: operation['x-tl-result'], value: response.example }];
  if (!schema || operation['x-tl-result'] === 'X') return [];
  const variants = schema.oneOf ?? [schema];
  return variants.flatMap(variant => {
    if (variant.type === 'object' && !variant.properties && !variant.$ref) return [];
    const name = variant.$ref?.split('/').pop() ?? schema['x-tl-type'];
    const value = schemaExample(variant, components);
    return value === undefined ? [] : [{ name, value }];
  });
}

/**
 * Показывает сворачиваемые примеры структуры до списка RPC-ошибок.
 * @param {Array} examples - Примеры ответа.
 */
function renderResponseExamples(examples) {
  const container = document.getElementById('response-examples');
  container.hidden = !examples.length;
  container.replaceChildren(textNode('h3', prototypeText('Response structure examples')), ...examples.map(({ name, value }) => {
    const details = document.createElement('details');
    details.append(textNode('summary', name || 'JSON'), textNode('pre', JSON.stringify(value, null, 2)));
    return details;
  }));
}

/** Строит пример из обязательных полей и одного элемента каждого массива. */
function schemaExample(schema, components, depth = 0, field = '') {
  if (!schema || depth > 12) return undefined;
  if (schema.example !== undefined) return schema.example;
  if (schema.$ref) return schemaExample(components[schema.$ref.split('/').pop()], components, depth + 1, field);
  if (schema.oneOf?.length) {
    const selected = schema.oneOf.find(item => /\/input(?:User|Peer)Self$/.test(item.$ref ?? '')) ?? schema.oneOf[0];
    return schemaExample(selected, components, depth + 1, field);
  }
  const constructor = schema.properties?._?.enum?.[0];
  if (constructor && !schema.required && components[constructor]) {
    return schemaExample(components[constructor], components, depth + 1, field);
  }
  if (schema.enum?.length) return schema.enum[0];
  if (schema.type === 'array') {
    const item = schemaExample(schema.items, components, depth + 1, field);
    return item === undefined ? [] : [item];
  }
  if (schema.type === 'object') {
    return Object.fromEntries((schema.required ?? []).map(name =>
      [name, schemaExample(schema.properties[name], components, depth + 1, name)]
    ).filter(([, value]) => value !== undefined));
  }
  if (schema.type === 'integer' || schema.type === 'number') return 0;
  if (schema.type === 'boolean') return false;
  if (schema['x-tl-type'] === 'long') return '0';
  if (field === 'address' || field === 'addresses') return prototypeText('<wallet address>');
  return '';
}
