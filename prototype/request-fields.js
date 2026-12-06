/** @fileoverview Редактор полей конструктора InputUser для локального прототипа. */
const fieldSpecs = {
  inputUserSelf: [],
  inputUserEmpty: [],
  inputUser: [
    ['user_id', 'long', 'User ID.'],
    ['access_hash', 'long', 'The access_hash value from the user constructor.'],
  ],
  inputUserFromMessage: [
    ['peer', 'InputPeer', 'Chat where the user was encountered.'],
    ['msg_id', 'int', 'Message ID.'],
    ['user_id', 'long', 'ID of the user encountered in the message.'],
  ],
};
const userKind = document.getElementById('user-kind');
const userFields = document.getElementById('user-fields');

/** Показывает поля выбранного конструктора и восстанавливает их значения. */
function displayUserFields(value = { _: userKind.value }) {
  userKind.value = value._;
  document.getElementById('user-kind-description').textContent = userKind.selectedOptions[0].dataset.description;
  userFields.replaceChildren();
  for (const [name, type, description] of fieldSpecs[value._]) {
    const label = document.createElement('label');
    label.textContent = name + ' · ' + type;
    const hint = document.createElement('small');
    hint.textContent = prototypeText(description);
    const input = document.createElement(type === 'InputPeer' ? 'textarea' : 'input');
    input.name = name;
    input.value = value[name] === undefined ? '' : type === 'InputPeer' ? JSON.stringify(value[name], null, 2) : value[name];
    if (type !== 'InputPeer') input.inputMode = 'numeric';
    label.append(hint, input);
    userFields.append(label);
  }
}

/** Собирает запрос и сохраняет точность 64-битных аргументов. */
function readUserFields() {
  const id = { _: userKind.value };
  for (const [name, type] of fieldSpecs[id._]) {
    const value = userFields.querySelector('[name="' + name + '"]').value.trim();
    if (type === 'InputPeer') {
      let peer;
      try { peer = JSON.parse(value); } catch { throw new Error(prototypeText('The peer field must contain a JSON object.')); }
      if (!peer || typeof peer._ !== 'string') throw new Error(prototypeText('Specify a constructor in the peer._ field.'));
      id[name] = peer;
    } else {
      if (!/^-?\d+$/.test(value)) throw new Error(prototypeText('Enter an integer in the {name} field.', { name }));
      const integer = BigInt(value);
      const bits = type === 'int' ? 32n : 64n;
      const limit = 1n << (bits - 1n);
      if (integer < -limit || integer >= limit) throw new Error(prototypeText('The value in {name} is outside the {type} range.', { name, type }));
      id[name] = type === 'long' ? integer.toString() : Number(integer);
    }
  }
  return { id };
}

/** Переключает редактор и сохраняет введённые значения при переходе. */
function changeRequestMode(fields) {
  const container = document.getElementById('request-fields');
  const editor = document.getElementById('request-editor');
  const input = document.getElementById('request');
  const error = document.getElementById('fields-error');
  const profile = method === 'users.getFullUser';
  if (container.hidden !== fields) return;
  try {
    if (fields && !profile) {
      const body = JSON.parse(input.value);
      if (!body || typeof body !== 'object' || Array.isArray(body)) throw new Error(prototypeText('The request body must be a JSON object.'));
      const properties = methodRequest().schema?.properties ?? {};
      if (Object.keys(body).some(key => !Object.hasOwn(properties, key))) throw new Error(prototypeText('The JSON contains fields that are not in the method schema.'));
      displayGenericFields(body);
    } else if (fields) {
      const body = JSON.parse(input.value);
      if (!body?.id || !Object.hasOwn(fieldSpecs, body.id._)) throw new Error();
      const allowed = new Set(['_', ...fieldSpecs[body.id._].map(([name]) => name)]);
      if (Object.keys(body).length !== 1 || Object.keys(body.id).some(key => !allowed.has(key))) throw new Error();
      displayUserFields(body.id);
    } else {
      input.value = JSON.stringify(profile ? readUserFields() : readGenericFields(false), null, 2);
      input.dispatchEvent(new Event('input'));
    }
  } catch (failure) {
    error.textContent = fields && profile ? prototypeText('The JSON must contain one supported constructor in the id field.') : failure instanceof SyntaxError ? prototypeText('Invalid JSON.') : failure.message;
    error.hidden = false;
    return;
  }
  error.hidden = true;
  container.hidden = !fields;
  for (const child of container.children) child.hidden = child.id === 'generic-fields' ? profile : !profile;
  editor.hidden = fields;
  document.getElementById('mode-fields').setAttribute('aria-pressed', String(fields));
  document.getElementById('mode-json').setAttribute('aria-pressed', String(!fields));
}

userKind.addEventListener('change', () => displayUserFields());
document.getElementById('mode-fields').addEventListener('click', () => changeRequestMode(true));
document.getElementById('mode-json').addEventListener('click', () => changeRequestMode(false));
