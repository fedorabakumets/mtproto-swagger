/** @fileoverview Представление ответа локального вызова MTProto и команды cURL без ключей сессии. */
(() => {
  const hidden = '[скрыто]';
  const secretKey = /^(?:api[_-]?(?:id|key|hash)|access[_-]?token|authorization|proxy[_-]?authorization|(?:set[_-]?)?cookie|password|session(?:[_-]?string)?|string[_-]?session|token|auth[_-]?key|x[_-]?api[_-]?key)$/i;
  const inlineCredential = /(?:1(?:[A-Za-z0-9_-]{367}|[A-Za-z0-9_-]{351})=|\b\d{7,15}:[A-Za-z0-9_-]{30,}\b)/gi;

  /** Возвращает текст для отчёта, скрывая узнаваемые форматы ключей. */
  function redactText(value) {
    return value.replace(inlineCredential, hidden);
  }

  /**
   * Исключает чувствительные значения из JSON перед отображением или копированием.
   * @param value - Разобранное содержимое запроса либо ответа.
   * @returns Копия для интерфейса с замаскированными ключами.
   */
  function redact(value) {
    if (typeof value === 'string') return redactText(value);
    if (Array.isArray(value)) return value.map(redact);
    if (value && typeof value === 'object') {
      return Object.fromEntries(Object.entries(value).map(([key, item]) =>
        [redactText(key), secretKey.test(key) ? hidden : redact(item)]));
    }
    return value;
  }

  /** Экранирует строковый литерал PowerShell. */
  function psString(value) {
    return "'" + value.replace(/['‘’]/g, quote => quote + quote) + "'";
  }

  /**
   * Формирует команду для PowerShell с ключами из окружения.
   * @param url - Адрес без учётных данных и строки запроса.
   * @param method - HTTP-метод.
   * @param request - Объект запроса MTProto без ключей подключения.
   * @returns Готовый фрагмент PowerShell.
   */
  function curlCommand(url, method, request) {
    const payload = JSON.stringify({ method: redact(String(request?.method ?? '')), request: redact(request?.request ?? {}) });
    return [
      '& {',
      "  $env:TG_API_ID = 'YOUR_API_ID'",
      "  $env:TG_API_HASH = 'YOUR_API_HASH'",
      "  $env:TG_SESSION_STRING = 'YOUR_STRING_SESSION'",
      '',
      '  $OutputEncoding = [System.Text.UTF8Encoding]::new($false)',
      '  $mtRequest = ConvertFrom-Json -InputObject ' + psString(payload),
      '  $mtRequest | Add-Member -NotePropertyMembers @{',
      '    api_id = $env:TG_API_ID',
      '    api_hash = $env:TG_API_HASH',
      '    session = $env:TG_SESSION_STRING',
      '    confirmed = $true',
      '  }',
      '  $mtRequest | ConvertTo-Json -Depth 100 -Compress |',
      "    curl.exe --request " + method + " --header 'Content-Type: application/json; charset=utf-8' --data-binary '@-' " + psString(url),
      '}',
    ].join('\n');
  }

  /** Создаёт подписанный блок с кодом или данными. */
  function appendValue(host, title, value) {
    const section = document.createElement('section');
    section.className = 'live-response-section';
    const heading = document.createElement('h3');
    heading.className = 'live-response-heading';
    heading.textContent = title;
    const block = document.createElement('pre');
    block.className = 'live-response-body';
    block.textContent = value;
    section.append(heading, block);
    host.append(section);
    return heading;
  }

  /**
   * Показывает адрес, код HTTP, данные и заголовки завершившегося вызова.
   * @param container - Элемент под результат конкретного вызова.
   * @param options - Адрес, запрос, полученный ответ, разобранные данные и язык интерфейса.
   */
  function renderMethodResponse(container, { url, method, request, response, data, english, direct }) {
    if (direct) {
      const panel = document.createElement('div');
      panel.className = 'live-response';
      const label = response.ok ? (english ? 'Telegram response' : 'Ответ Telegram')
        : (english ? 'Telegram call failed' : 'Ошибка вызова Telegram');
      // Показывает параметры подтверждённого вызова без ключей подключения.
      appendValue(panel, english ? 'Request' : 'Запрос', JSON.stringify(redact(request), null, 2));
      appendValue(panel, label, JSON.stringify(redact(data), null, 2));
      container.replaceChildren(panel);
      return;
    }
    const safeUrl = new URL(url, window.location.origin);
    safeUrl.username = safeUrl.password = safeUrl.search = safeUrl.hash = '';
    const address = redactText(safeUrl.href);
    const verb = /^[A-Z]+$/.test(method) ? method : 'POST';
    const panel = document.createElement('div');
    panel.className = 'live-response';

    const header = document.createElement('div');
    header.className = 'live-response-meta';
    const label = document.createElement('span');
    label.textContent = english ? 'Server response' : 'Ответ сервера';
    const status = document.createElement('strong');
    status.className = 'live-response-status';
    status.dataset.error = String(!response.ok);
    status.textContent = `HTTP ${response.status}`;
    header.append(label, status);
    panel.append(header);

    const command = curlCommand(address, verb, request);
    const heading = appendValue(panel, 'curl · PowerShell', command);
    const copy = document.createElement('button');
    copy.type = 'button';
    copy.className = 'live-response-copy';
    copy.textContent = english ? 'Copy' : 'Копировать';
    copy.setAttribute('aria-label', english ? 'Copy cURL command' : 'Скопировать команду cURL');
    copy.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(command);
        copy.textContent = english ? 'Copied' : 'Скопировано';
      } catch {
        copy.textContent = english ? 'Select and copy' : 'Выделите команду';
      }
    });
    heading.append(' ', copy);
    const note = document.createElement('p');
    note.textContent = english
      ? 'Replace the three placeholders at the start of the command before running it.'
      : 'Перед запуском замените три заглушки в начале команды своими данными.';
    heading.parentElement.append(note);

    appendValue(panel, english ? 'Request URL' : 'Адрес запроса', address);
    appendValue(panel, english ? 'Response body' : 'Тело ответа', JSON.stringify(redact(data), null, 2) ?? '');
    const headers = Array.from(response.headers, ([key, value]) => `${key}: ${secretKey.test(key) ? hidden : redactText(value)}`);
    appendValue(panel, english ? 'Response headers' : 'Заголовки ответа', headers.join('\n') || '—');
    container.replaceChildren(panel);
  }

  window.renderMethodResponse = renderMethodResponse;
})();
