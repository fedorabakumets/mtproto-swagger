/** @fileoverview Диалог подтверждения вызовов MTProto со своей сессией. */
(() => {
  const en = document.documentElement.lang !== 'ru';
  const base = document.getElementById('session-dialog');
  const direct = window.mtprotoBrowser;
  const sessionKey = 'mtproto-swagger:browser-session';
  let credentials = restoreCredentials();

  /** Возвращает имя первого поля с неверным форматом. */
  function invalidCredential(values) {
    if (!values || !/^[1-9][0-9]{0,9}$/.test(values.api_id) || Number(values.api_id) > 2147483647) return 'api_id';
    // Одного API ID достаточно для вызова без авторизации аккаунта.
    if (direct && !values.api_hash && !values.session) return '';
    if (!/^[a-f0-9]{32}$/i.test(values.api_hash)) return 'api_hash';
    const session = typeof values.session === 'string' ? values.session : '';
    if (direct ? !direct.normalizeSession(session) : !/^1(?:[A-Za-z0-9_-]{351}|[A-Za-z0-9_-]{367})=$/.test(session)) return 'session';
    return '';
  }

  /** Восстанавливает ключи только для прямого подключения к Telegram. */
  function restoreCredentials() {
    if (!direct) return undefined;
    try {
      const values = JSON.parse(sessionStorage.getItem(sessionKey));
      return invalidCredential(values) ? undefined : values;
    } catch {
      return undefined;
    }
  }

  /** Обновляет ключи в памяти и, если возможно, в хранилище вкладки. */
  function updateCredentials(values) {
    credentials = values;
    if (direct) {
      try {
        if (values) sessionStorage.setItem(sessionKey, JSON.stringify(values));
        else sessionStorage.removeItem(sessionKey);
      } catch {
        // При отключённом хранилище форма продолжает работать в памяти страницы.
      }
    }
    updateAuth();
  }

  /**
   * Создаёт отдельный диалог на основе общей формы сессии.
   * @param prefix - Префикс идентификаторов элементов.
   * @returns Диалог с настроенными подписями.
   */
  function createDialog(prefix) {
    const modal = base.cloneNode(true);
    for (const element of modal.querySelectorAll('[id]')) element.id = prefix + '-' + element.id;
    modal.id = prefix + '-dialog';
    modal.setAttribute('aria-labelledby', prefix + '-session-title');
    modal.className = 'local-forward-dialog';
    document.body.append(modal);
    return modal;
  }

  const authDialog = createDialog('authorize');
  const authForm = authDialog.querySelector('form');
  const authStatus = authDialog.querySelector('[role=status]');
  // В статической версии место кнопки задано до загрузки клиента.
  const authorize = document.querySelector('.intro-browser .local-authorize') ?? document.createElement('button');
  authorize.type = 'button';
  authorize.className = 'local-authorize';
  if (!authorize.isConnected) {
    if (direct) document.querySelector('.intro-actions').prepend(authorize);
    else {
      const actions = document.createElement('div');
      actions.className = 'local-authorize-actions';
      actions.append(authorize);
      document.getElementById('swagger-status').before(actions);
    }
  }
  authDialog.querySelector('h2').textContent = direct ? 'Telegram API' : (en ? 'Server variables' : 'Переменные сервера');
  authDialog.querySelector('p').textContent = direct
    ? (en ? 'API ID is required. Add both API hash and StringSession to call as your account. This tab remembers these settings across reloads.' : 'API ID обязателен. Для вызовов от имени аккаунта укажите также API hash и StringSession. Настройки сохраняются при обновлении этой вкладки.')
    : en
    ? 'Credentials stay in this tab until reload or disconnect. They are sent to the server only when you confirm a call.'
    : 'Ключи остаются в памяти вкладки до обновления или отключения. Сервер получает их только при подтверждённом вызове.';
  if (direct) {
    const sessionInput = authForm.elements.namedItem('session');
    sessionInput.removeAttribute('maxlength');
    sessionInput.required = false;
    authForm.elements.namedItem('api_hash').required = false;
    sessionInput.parentElement.firstChild.textContent = 'Telethon / Teleproto StringSession ';
  }
  authForm.querySelector('[type=submit]').textContent = 'Authorize';
  const closeAuth = authForm.querySelector('[type=button]');
  closeAuth.textContent = en ? 'Close' : 'Закрыть';
  closeAuth.addEventListener('click', () => authDialog.close());

  const disconnect = document.createElement('button');
  disconnect.type = 'button';
  disconnect.textContent = en ? 'Disconnect' : 'Отключить';
  closeAuth.after(disconnect);

  /** Обновляет индикатор наличия ключей в памяти вкладки. */
  function updateAuth() {
    authorize.textContent = credentials?.session
      ? (en ? '🔑 Session connected' : '🔑 Сессия подключена')
      : credentials ? (en ? '🔑 API ID set' : '🔑 API ID задан') : '🔑 Authorize';
    disconnect.hidden = !credentials;
    for (const lock of document.querySelectorAll('.local-method-authorize.authorization__btn')) {
      updateMethodLock(lock);
    }
  }
  updateAuth();
  /** Открывает настройки и подставляет ранее заданный API ID. */
  function openAuthorize() {
    authForm.elements.namedItem('api_id').value = credentials?.api_id ?? '';
    authDialog.showModal();
  }
  authorize.addEventListener('click', openAuthorize);
  authorize.disabled = false;
  authDialog.addEventListener('close', () => {
    authForm.reset();
    authStatus.textContent = '';
  });
  authForm.addEventListener('submit', event => {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(authForm));
    for (const name of Object.keys(values)) values[name] = values[name].trim();
    const invalid = invalidCredential(values);
    if (invalid) {
      const field = invalid === 'api_id' ? 'API ID' : invalid === 'api_hash' ? 'API hash' : 'StringSession';
      authStatus.textContent = en ? 'Invalid format: ' + field + '.' : 'Неверный формат поля «' + field + '».';
      authForm.elements.namedItem(invalid).focus();
      return;
    }
    if (direct && values.session) values.session = direct.normalizeSession(values.session);
    updateCredentials(values);
    authDialog.close();
  });
  disconnect.addEventListener('click', () => {
    updateCredentials(undefined);
    authDialog.close();
  });
  window.addEventListener('pagehide', () => {
    if (!direct) credentials = undefined;
    authForm.reset();
    updateAuth();
  });

  const dialog = createDialog('forward');
  const form = dialog.querySelector('form');
  const submit = form.querySelector('[type=submit]');
  const back = form.querySelector('[type=button]');
  const result = form.querySelector('[role=status]');
  const dialogTitle = dialog.querySelector('h2');
  dialog.querySelector('p').remove();
  for (const field of form.querySelectorAll('input')) field.closest('label').remove();
  const fieldList = document.createElement('div');
  fieldList.className = 'local-method-fields';
  form.insertBefore(fieldList, submit.parentElement);
  let fields = [];
  let schemas;

  /**
   * Загружает схему аргументов выбранной операции.
   * @param name - Идентификатор метода TL.
   * @returns Схема тела запроса.
   */
  async function loadSchema(name) {
    schemas ??= fetch('/openapi.json?lang=' + encodeURIComponent(document.documentElement.lang))
      .then(response => {
        if (!response.ok) throw new Error();
        return response.json();
      })
      .catch(error => { schemas = undefined; throw error; });
    const spec = await schemas;
    const operation = Object.values(spec.paths).find(path => path.post?.operationId === name)?.post;
    if (!operation) throw new Error();
    const id = operation['x-browser-schema-id'];
    if (direct && id != null && (Number(id) >>> 0) !== direct.requestClass(name)?.CONSTRUCTOR_ID >>> 0) {
      throw new Error(en ? 'The method signature changed in Teleproto.' : 'Сигнатура метода изменилась в Teleproto.');
    }
    return operation['x-tl-request-schema'] ?? operation.requestBody?.content?.['application/json']?.schema ?? {};
  }

  /**
   * Создаёт отдельные поля ввода на основе схемы метода.
   * @param schema - Схема JSON запроса.
   * @param list - Контейнер полей.
   * @returns Элементы ввода и их метаданные.
   */
  function renderFields(schema, list = fieldList) {
    const required = new Set(schema.required ?? []);
    const rows = Object.entries(schema.properties ?? {});
    list.replaceChildren();
    const rendered = rows.map(([name, property]) => {
      const row = document.createElement('label');
      const heading = document.createElement('span');
      const kind = property['x-tl-type'] ?? property.type;
      heading.textContent = name + (required.has(name) ? ' *' : '') + ' · ' + kind;
      row.append(heading);
      if (property.description) {
        const description = document.createElement('small');
        description.textContent = property.description.replace(/\[([^\]]+)\]\([^)]*\)/g, '$1');
        row.append(description);
      }
      const inputUser = kind === 'InputUser';
      const complex = ['array', 'object'].includes(property.type);
      const control = document.createElement(property.type === 'boolean' ? 'select' : complex || name === 'message' ? 'textarea' : 'input');
      control.name = name;
      if (property.type === 'boolean') {
        control.add(new Option(en ? 'Select' : 'Выберите', ''));
        control.add(new Option('true', 'true'));
        if (kind !== 'true') control.add(new Option('false', 'false'));
        if (!required.has(name)) control.options[0].text = en ? 'Omit' : 'Не передавать';
      } else {
        control.placeholder = complex ? (property.type === 'array' ? '[…]' : '{"_": "…"}') : name;
        if (property.example && complex) control.placeholder = JSON.stringify(property.example);
        if (control.tagName === 'TEXTAREA') control.rows = 2;
        if (['integer', 'number'].includes(property.type)) control.inputMode = 'decimal';
      }
      control.required = required.has(name) && kind !== 'string';
      row.append(control);
      const item = document.createElement('div');
      item.append(row);
      let empty;
      if (kind === 'string' && !required.has(name)) {
        const toggle = document.createElement('label');
        toggle.className = 'local-empty-string';
        empty = document.createElement('input');
        empty.type = 'checkbox';
        toggle.append(empty, en ? 'Send an empty string' : 'Передать пустую строку');
        item.append(toggle);
      }
      list.append(item);
      return { control, empty, kind, property, inputUser };
    });
    if (!rows.length) list.textContent = en ? 'This method takes no arguments.' : 'У метода нет аргументов.';
    return rendered;
  }

  /**
   * Собирает аргументы с сохранением точности значений TL long.
   * @param inputs - Поля текущей формы.
   * @param allowIncomplete - Разрешает пропустить незаполненные обязательные поля при смене режима.
   * @returns Объект для предпросмотра запроса.
   */
  function readFields(inputs = fields, allowIncomplete = false) {
    const values = [];
    for (const { control, empty, kind, property, inputUser } of inputs) {
      const raw = control.value;
      if (allowIncomplete && raw === '' && control.required) continue;
      if (raw === '' && !control.required && !empty?.checked && kind === 'string') {
        if (empty) continue;
      } else if (raw === '' && !control.required) continue;
      const parse = ['boolean', 'integer', 'number', 'array', 'object'].includes(property.type);
      try {
        const value = kind === 'string' && empty?.checked ? '' : parse ? JSON.parse(raw) : raw;
        if (inputUser && (typeof value?._ !== 'string' || !value._)) throw new Error();
        if (property.type === 'integer' && !Number.isInteger(value)) throw new Error();
        if (property.type === 'number' && !Number.isFinite(value)) throw new Error();
        if (property.type === 'array' && !Array.isArray(value)) throw new Error();
        if (property.type === 'object' && (!value || Array.isArray(value) || typeof value !== 'object')) throw new Error();
        values.push([control.name, value]);
      } catch {
        if (inputUser) {
          throw new Error(en ? 'Enter an InputUser object with a "_" field.'
            : 'Укажите объект InputUser с полем «_».');
        }
        throw new Error((en ? 'Check the value of ' : 'Проверьте значение поля ') + control.name + '.');
      }
    }
    return Object.fromEntries(values);
  }
  let method;
  let operationCard;
  let pending;
  let sending = false;

  /**
   * Удаляет ключи подключения и их значения из данных для отображения.
   * @param value - Часть запроса или ответа.
   * @param secrets - Текущие ключи подключения.
   * @returns Данные, которые можно показать и скопировать.
   */
  function redact(value, secrets) {
    if (typeof value === 'string') {
      return secrets.reduce((text, secret) => text.replaceAll(secret, '[скрыто]'), value);
    }
    if (Array.isArray(value)) return value.map(item => redact(item, secrets));
    if (value && typeof value === 'object') {
      return Object.fromEntries(Object.entries(value).map(([key, item]) => [
        redact(key, secrets),
        /^(api_?hash|session(?:_?string)?|password|authorization|access_?token)$/i.test(key) ? '[скрыто]' : redact(item, secrets),
      ]));
    }
    return value;
  }

  /**
   * Помещает фактический ответ перед таблицей статусов операции.
   * @param card - Раскрытая карточка текущего метода.
   * @param details - Данные вызова без ключей подключения.
   * @returns Появился ли результат в карточке.
   */
  function showResponse(card, details) {
    const section = card?.querySelector('.responses-wrapper');
    const table = section?.querySelector('.responses-table');
    if (!section?.isConnected || typeof window.renderMethodResponse !== 'function') return false;
    let panel = section.querySelector('.local-method-response-panel');
    if (!panel) {
      panel = document.createElement('div');
      panel.className = 'local-method-response-panel';
      panel.tabIndex = -1;
      panel.setAttribute('role', 'region');
      panel.setAttribute('aria-label', en ? 'Server response' : 'Ответ сервера');
      if (table) table.before(panel);
      else (section.querySelector('.responses-inner') ?? section).append(panel);
    }
    panel.replaceChildren();
    window.renderMethodResponse(panel, details);
    dialog.close();
    requestAnimationFrame(() => {
      panel.focus({ preventScroll: true });
      panel.scrollIntoView({ block: 'nearest' });
    });
    return true;
  }

  /** Возвращает форму к вводу без сохранения секретов. */
  function clear() {
    pending = undefined;
    fieldList.inert = false;
    fieldList.hidden = false;
    form.reset();
    submit.disabled = false;
    submit.textContent = en ? 'Preview' : 'Предпросмотр';
    back.textContent = en ? 'Close' : 'Закрыть';
    result.textContent = '';
  }
  clear();
  back.addEventListener('click', () => dialog.close());
  dialog.addEventListener('cancel', event => { if (sending) event.preventDefault(); });
  dialog.addEventListener('close', () => {
    clear();
    if (direct) document.body.append(dialog);
  });

  /**
   * Показывает аргументы перед отправкой запроса в Telegram.
   * @param request - Проверенный объект аргументов метода.
   */
  function previewRequest(request) {
    pending = request;
    fieldList.inert = true;
    const forwarding = method === 'messages.forwardMessages' && Array.isArray(request.id);
    const preview = forwarding
      ? (en ? 'Messages ' : 'Сообщения ') + request.id.join(', ') + ' · ' +
        JSON.stringify(request.from_peer) + ' → ' + JSON.stringify(request.to_peer)
      : JSON.stringify(request, null, 2);
    result.textContent = method + '\n' + preview;
    submit.textContent = forwarding
      ? (en ? 'Confirm and forward' : 'Подтвердить и переслать')
      : (en ? 'Confirm and run' : 'Подтвердить и выполнить');
  }

  /**
   * Показывает результат браузерного вызова или локальную ошибку в карточке.
   * @param card - Карточка операции.
   * @param details - Данные результата без ключей подключения.
   */
  function showBrowserResult(card, details) {
    if (!window.showSwaggerMtprotoResponse || !card?.isConnected) {
      result.textContent = JSON.stringify({ ...details.request, ...details.data }, null, 2);
      return;
    }
    window.showSwaggerMtprotoResponse(details);
    dialog.close();
    requestAnimationFrame(() => {
      const panel = card.querySelector('.mtproto-live-response');
      panel?.focus({ preventScroll: true });
      panel?.scrollIntoView({ block: 'nearest' });
    });
  }

  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (sending) return;
    if (!pending) {
      try {
        const request = readFields();
        previewRequest(request);
      } catch (error) {
        result.textContent = error.message;
      }
      return;
    }
    await executeRequest({ method, request: pending }, operationCard);
  });

  /**
   * Выполняет вызов и выводит результат в карточке метода.
   * @param request - Имя метода и аргументы.
   * @param card - Карточка операции Swagger.
   * @param button - Кнопка браузерного вызова.
   */
  async function executeRequest(request, card, button) {
    if (!credentials) {
      dialog.close();
      openAuthorize();
      if (direct) authStatus.textContent = en ? 'Enter your API ID to run this request.' : 'Укажите API ID, чтобы выполнить запрос.';
      return;
    }
    const secrets = [credentials.api_hash, credentials.session].filter(Boolean);
    const activeCredentials = credentials;
    clear();
    sending = true;
    if (button) button.disabled = true;
    submit.disabled = back.disabled = true;
    result.textContent = en ? 'Running…' : 'Выполняем…';
    try {
      if (direct) {
        let data;
        let ok = true;
        let rpcCode = null;
        const addresses = new Set();
        try {
          data = { result: await direct.call(activeCredentials, request.method, request.request, url => addresses.add(url)) };
        } catch (error) {
          ok = false;
          rpcCode = direct.rpcCode(error);
          data = { error: error.errorMessage ?? error.message };
          if (rpcCode !== null) data.error_code = rpcCode;
        }
        const publicData = redact(data, secrets);
        const publicRequest = redact(request, secrets);
        showBrowserResult(card, {
          request: publicRequest, addresses: redact([...addresses], secrets), ok, rpcCode, data: publicData,
        });
        return;
      }
      const body = JSON.stringify({ ...activeCredentials, ...request, confirmed: true });
      const response = await fetch('/api/method/call', {
        method: 'POST', credentials: 'omit', redirect: 'error', cache: 'no-store',
        headers: { 'Content-Type': 'application/json' }, body,
      });
      const responseBody = await response.text();
      let data;
      try {
        data = JSON.parse(responseBody);
      } catch {
        data = { error: responseBody };
      }
      const publicHeaders = new Headers();
      for (const key of ['content-type', 'content-length', 'date']) {
        const value = response.headers.get(key);
        if (value) publicHeaders.set(key, redact(value, secrets));
      }
      const publicData = redact(data, secrets);
      const displayed = showResponse(card, {
        url: new URL('/api/method/call', window.location.origin).href,
        method: 'POST',
        request: redact(request, secrets),
        response: { ok: response.ok, status: response.status, headers: publicHeaders },
        data: publicData,
        english: en,
      });
      if (!displayed) result.textContent = response.ok
        ? JSON.stringify(publicData.result, null, 2)
        : publicData.error;
    } catch {
      result.textContent = en ? 'Could not read the result. Check whether the action took effect before retrying.' : 'Ответ недоступен. Перед повтором проверь, выполнилось ли действие.';
    } finally {
      sending = false;
      submit.disabled = back.disabled = false;
      if (button) button.disabled = false;
    }
  }

  const root = document.getElementById('swagger-ui');
  /**
   * Открывает форму параметров для выбранной операции.
   * @param operation - Карточка операции Swagger.
   * @param name - Идентификатор метода TL.
   */
  async function openMethod(operation, name) {
    if (!credentials) {
      authDialog.showModal();
      return;
    }
    method = name;
    operationCard = operation;
    dialogTitle.textContent = name;
    fieldList.replaceChildren();
    clear();
    dialog.showModal();
    submit.disabled = true;
    result.textContent = en ? 'Loading fields…' : 'Загружаем поля…';
    try {
      const schema = await loadSchema(name);
      if (!dialog.open || method !== name) return;
      fields = renderFields(schema);
      result.textContent = '';
      submit.disabled = false;
    } catch (error) {
      if (dialog.open && method === name) result.textContent = error.message || (en ? 'Could not load fields.' : 'Не удалось загрузить поля.');
    }
  }

  /**
   * Читает параметры из редактора Swagger и выполняет браузерный вызов.
   * @param operation - Карточка операции Swagger.
   * @param name - Идентификатор метода TL.
   * @param button - Кнопка выполнения в карточке.
   */
  async function executeInline(operation, name, button) {
    if (sending || dialog.open || authDialog.open) return;
    const body = operation.querySelector('.opblock-section-request-body textarea.body-param__text');
    operation.querySelector('.mtproto-input-error')?.remove();
    try {
      const schema = await loadSchema(name);
      const inline = body && inlineEditors.get(body);
      if (inline && !inline.inputs && !inline.panel.hasAttribute('data-json')) throw new Error(en ? 'Fields are loading.' : 'Поля загружаются.');
      const request = inline && !inline.panel.hasAttribute('data-json')
        ? { ...inline.extra, ...readFields(inline.inputs) } : body ? JSON.parse(body.value) : {};
      if (!request || typeof request !== 'object' || Array.isArray(request)) {
        throw new Error(en ? 'Enter a JSON object.' : 'Введите объект JSON.');
      }
      for (const [key, property] of Object.entries(schema.properties ?? {})) {
        if (property['x-tl-type'] === 'InputUser' && Object.hasOwn(request, key)
            && (typeof request[key]?._ !== 'string' || !request[key]._)) {
          throw new Error(en ? 'Enter an InputUser object with a "_" field.'
            : 'Укажите объект InputUser с полем «_».');
        }
      }
      const missing = (schema.required ?? []).filter(key => !Object.hasOwn(request, key) || request[key] === null);
      if (missing.length) {
        throw new Error((en ? 'Required fields: ' : 'Заполните обязательные поля: ') + missing.join(', '));
      }
      if (!operation.isConnected || !button.isConnected || sending || dialog.open || authDialog.open) return;
      await executeRequest({ method: name, request }, operation, button);
    } catch (error) {
      const alert = document.createElement('p');
      alert.className = 'mtproto-input-error';
      alert.setAttribute('role', 'alert');
      alert.textContent = error instanceof SyntaxError
        ? (en ? 'Invalid JSON in the request body.' : 'В теле запроса некорректный JSON.')
        : error.message || (en ? 'Could not load fields.' : 'Не удалось загрузить поля.');
      operation.querySelector('.execute-wrapper, .opblock-body > .btn-group')?.before(alert);
      body?.focus();
    }
  }

  const inlineEditors = new WeakMap();

  /**
   * Переносит значения из JSON в поля, включая явно заданные пустые строки.
   * @param editor - Редактор JSON.
   * @param inputs - Поля текущего метода.
   * @returns Свойства JSON, для которых в форме нет поля.
   */
  function populateInlineFields(editor, inputs) {
    const values = JSON.parse(editor.value, (_key, value) => {
      if (Number.isInteger(value) && !Number.isSafeInteger(value)) {
        throw new Error(en ? 'Write large integers as decimal strings.' : 'Укажите большие целые числа строками.');
      }
      return value;
    });
    if (!values || typeof values !== 'object' || Array.isArray(values)) {
      throw new Error(en ? 'Enter a JSON object.' : 'Введите объект JSON.');
    }
    for (const { control, empty, property } of inputs) {
      const value = Object.hasOwn(values, control.name) ? values[control.name] : undefined;
      const isText = property.type === 'string';
      control.value = value == null ? '' : isText ? String(value) : JSON.stringify(value);
      if (empty) empty.checked = value === '';
      delete values[control.name];
    }
    return values;
  }

  /**
   * Встраивает отдельные поля перед редактором Swagger и сохраняет режим JSON.
   * @param editor - Штатное поле тела запроса.
   */
  async function mountInlineFields(editor) {
    const operation = editor.closest('.opblock');
    const link = operation?.querySelector('.opblock-summary-path a');
    if (!link || inlineEditors.has(editor)) return;
    const name = decodeURIComponent(link.hash.split('/').pop());
    const panel = document.createElement('div');
    panel.className = 'mtproto-inline-fields';
    const list = document.createElement('div');
    list.className = 'local-method-fields';
    list.textContent = en ? 'Loading fields…' : 'Загружаем поля…';
    const toggle = document.createElement('button');
    toggle.type = 'button';
    toggle.className = 'btn';
    toggle.textContent = en ? 'Edit JSON' : 'Редактировать JSON';
    toggle.disabled = true;
    const status = document.createElement('div');
    status.setAttribute('role', 'status');
    panel.append(list, toggle, status);
    const entry = { panel, inputs: undefined };
    inlineEditors.set(editor, entry);
    editor.before(panel);
    try {
      const schema = await loadSchema(name);
      if (!editor.isConnected) return;
      entry.inputs = renderFields(schema, list);
      /** Переключает редактор после успешного переноса значений. */
      function setJsonMode(json) {
        panel.toggleAttribute('data-json', json);
        list.hidden = json;
        toggle.textContent = json
          ? (en ? 'Use separate fields' : 'Заполнить отдельные поля')
          : (en ? 'Edit JSON' : 'Редактировать JSON');
      }
      try {
        entry.extra = populateInlineFields(editor, entry.inputs);
      } catch {
        setJsonMode(true);
      }
      toggle.disabled = false;
      toggle.addEventListener('click', () => {
        status.textContent = '';
        const json = !panel.hasAttribute('data-json');
        try {
          if (json) {
            const values = { ...entry.extra, ...readFields(entry.inputs, true) };
            Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(editor, JSON.stringify(values, null, 2));
            editor.dispatchEvent(new Event('input', { bubbles: true }));
          } else {
            entry.extra = populateInlineFields(editor, entry.inputs);
          }
          setJsonMode(json);
        } catch (error) {
          status.textContent = error instanceof SyntaxError
            ? (en ? 'Invalid JSON in the request body.' : 'В теле запроса некорректный JSON.')
            : error.message;
        }
      });
    } catch {
      panel.setAttribute('data-json', '');
      panel.hidden = true;
    }
  }

  /**
   * Обновляет иконку Swagger в карточке в зависимости от общей сессии.
   * @param button - Кнопка авторизации метода.
   */
  function updateMethodLock(button) {
    const symbol = credentials?.session ? 'locked' : 'unlocked';
    const icon = button.querySelector('svg');
    icon.setAttribute('class', symbol);
    icon.querySelector('use').setAttribute('href', '#' + symbol);
    button.title = credentials?.session
      ? (en ? 'Session connected' : 'Сессия подключена')
      : (en ? 'Configure Telegram API access' : 'Настроить доступ к Telegram API');
    button.setAttribute('aria-label', button.title);
  }

  // Штатный Execute запускает прямой вызов MTProto.
  if (direct) {
    root.addEventListener('click', event => {
      const cancel = event.target.closest('.try-out__btn.cancel');
      const cancelledCard = cancel?.closest('.opblock');
      cancelledCard?.querySelector('.mtproto-input-error')?.remove();
      const button = event.target.closest('button.execute');
      if (!button) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      const operation = button.closest('.opblock');
      const link = operation?.querySelector('.opblock-summary-path a');
      const name = link && decodeURIComponent(link.hash.split('/').pop());
      if (name && /^[A-Za-z][A-Za-z0-9_.]*$/.test(name) && direct.requestClass(name)) {
        void executeInline(operation, name, button);
      }
    }, true);
  }
  new MutationObserver(() => {
    for (const summary of root.querySelectorAll('.opblock-summary:not(:has(> .local-method-authorize))')) {
      const key = document.createElement('button');
      key.type = 'button';
      key.className = direct ? 'local-method-authorize authorization__btn' : 'local-method-authorize';
      if (direct) {
        const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        svg.setAttribute('width', '20');
        svg.setAttribute('height', '20');
        svg.setAttribute('aria-hidden', 'true');
        svg.append(document.createElementNS(svg.namespaceURI, 'use'));
        key.append(svg);
        updateMethodLock(key);
      } else {
        key.textContent = '🔑';
        key.title = en ? 'Authorize Telegram session' : 'Подключить сессию Telegram';
        key.setAttribute('aria-label', key.title);
      }
      key.addEventListener('click', event => {
        event.stopPropagation();
        authDialog.showModal();
      });
      const expand = summary.querySelector(':scope > .opblock-control-arrow');
      if (expand) expand.before(key);
      else summary.append(key);
    }
    if (direct) {
      if (dialog.open && !dialog.isConnected) dialog.close();
      for (const panel of root.querySelectorAll('.mtproto-inline-fields')) {
        const editor = panel.nextElementSibling;
        if (!editor || inlineEditors.get(editor)?.panel !== panel) panel.remove();
      }
      for (const editor of root.querySelectorAll('.opblock-section-request-body textarea.body-param__text')) {
        if (!inlineEditors.has(editor)) void mountInlineFields(editor);
      }
      return;
    }
    for (const body of root.querySelectorAll('.opblock-body:not(:has(.local-forward-open))')) {
      const operation = body.closest('.opblock');
      const link = operation?.querySelector('.opblock-summary-path a');
      if (!link) continue;
      const name = decodeURIComponent(link.hash.split('/').pop());
      if (!/^[A-Za-z][A-Za-z0-9_.]*$/.test(name)) continue;
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'btn local-forward-open';
      button.textContent = name === 'users.getFullUser'
        ? (en ? 'Try with session' : 'Попробовать с сессией')
        : (en ? 'Try it out' : 'Попробовать');
      button.addEventListener('click', () => openMethod(operation, name));
      const header = body.querySelector('.opblock-section-request-body > .opblock-section-header');
      if (header) header.append(button);
      else body.prepend(button);
    }
  }).observe(root, { childList: true, subtree: true });
})();
