/** @fileoverview Редактор параметров из OpenAPI для произвольного метода. */
const genericFields = document.getElementById('generic-fields');

/** Выводит поля схемы и восстанавливает значения из редактора JSON. */
function displayGenericFields(body) {
  const schema = methodRequest().schema ?? {};
  const required = new Set(schema.required);
  genericFields.replaceChildren();
  const entries = Object.entries(schema.properties ?? {});
  if (!entries.length) genericFields.append(textNode('p', prototypeText('This method has no parameters.')));
  for (const [name, field] of entries) {
    const label = textNode('label', name + ' · ' + (field['x-tl-type'] ?? field.type) + (required.has(name) ? ' *' : ''));
    const input = document.createElement(['object', 'array'].includes(field.type) ? 'textarea' : field.type === 'boolean' ? 'select' : 'input');
    input.name = name;
    if (field.type === 'boolean') {
      for (const [value, caption] of [['', prototypeText('Not set')], ['true', 'true'], ['false', 'false']]) {
        const option = textNode('option', caption);
        option.value = value;
        input.append(option);
      }
    }
    if (field.type === 'array' || field.type === 'object') {
      input.placeholder = field.type === 'array' ? '[]' : '{}';
      input.rows = 3;
    }
    if (Object.hasOwn(body, name)) input.value = typeof body[name] === 'string' ? body[name] : JSON.stringify(body[name]);
    const hint = parameterDescription(field);
    if (hint) {
      const description = document.createElement('small');
      appendParameterDescription(description, hint);
      label.append(description);
    }
    label.append(input);
    genericFields.append(label);
  }
}

/** Преобразует введённые значения по типам схемы и проверяет обязательные поля. */
function readGenericFields(validateRequired = true) {
  const schema = methodRequest().schema ?? {};
  const required = new Set(schema.required);
  const entries = [];
  for (const input of genericFields.querySelectorAll('[name]')) {
    const field = schema.properties[input.name];
    const blank = input.value.trim() === '';
    if (blank && validateRequired && required.has(input.name)) throw new Error(prototypeText('Fill in the {name} field.', { name: input.name }));
    if (blank) continue;
    let value = input.value;
    try {
      if (field.type !== 'string') value = JSON.parse(value);
      if (field.type === 'integer' && !Number.isSafeInteger(value)) throw new Error();
      if (field.type === 'number' && !Number.isFinite(value)) throw new Error();
      if (field.type === 'array' && !Array.isArray(value)) throw new Error();
      if (field.type === 'object' && (!value || typeof value !== 'object' || Array.isArray(value))) throw new Error();
      if (field.type === 'boolean' && typeof value !== 'boolean') throw new Error();
      if (field['x-tl-type'] === 'long' && (!/^-?\d+$/.test(value) || BigInt(value) < -(1n << 63n) || BigInt(value) >= (1n << 63n))) throw new Error();
    } catch {
      throw new Error(prototypeText('Check the value of the {name} field.', { name: input.name }));
    }
    entries.push([input.name, value]);
  }
  return Object.fromEntries(entries);
}
