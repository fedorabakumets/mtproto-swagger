/** @fileoverview Диалог разовой проверки Telethon-сессии. */
(() => {
  const dialog = document.getElementById('session-dialog');
  const form = document.getElementById('session-form');
  const result = document.getElementById('session-result');
  const submit = document.getElementById('session-submit');
  const open = document.getElementById('session-open');
  const close = document.getElementById('session-close');
  const english = document.documentElement.lang !== 'ru';
  const errors = {
    400: 'Проверьте API ID, API hash и формат Telethon StringSession.',
    422: 'Telegram отклонил сессию. Проверьте авторизацию и отключите её в других приложениях.',
    429: 'Слишком много проверок. Попробуйте позже.',
    503: 'Проверка сессий временно недоступна.',
    504: 'Telegram не ответил вовремя.',
  };
  if (english) {
    document.getElementById('session-title').textContent = 'Check your session';
    document.getElementById('session-note').textContent = 'The server uses your credentials for one Telegram check. Use a separate session and disconnect it from other apps before checking.';
    open.textContent = 'Check your session';
    submit.textContent = 'Check';
    close.textContent = 'Close';
  }

  open.addEventListener('click', () => dialog.showModal());
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => {
    form.reset();
    result.textContent = '';
  });

  /**
   * Отправляет данные только в теле запроса и выводит результат как текст.
   * @param event - Событие отправки формы.
   */
  async function check(event) {
    event.preventDefault();
    submit.disabled = true;
    result.textContent = english ? 'Checking…' : 'Проверяем…';
    try {
      const response = await fetch('/api/session/check', {
        method: 'POST',
        credentials: 'omit',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.fromEntries(new FormData(form))),
      });
      const data = await response.json();
      if (!dialog.open) return;
      if (!response.ok) {
        result.textContent = english ? data.error : errors[response.status] || 'Не удалось проверить сессию.';
        return;
      }
      const name = [data.first_name, data.last_name].filter(Boolean).join(' ');
      result.textContent = [english ? 'Session is active' : 'Сессия активна', name, data.username && '@' + data.username, 'ID ' + data.id].filter(Boolean).join(' · ');
    } catch {
      if (dialog.open) result.textContent = english ? 'Could not check the session.' : 'Не удалось проверить сессию.';
    } finally {
      submit.disabled = false;
    }
  }

  form.addEventListener('submit', check);
})();
