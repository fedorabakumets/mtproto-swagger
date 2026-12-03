/** @fileoverview Прямое подключение к Telegram для статической версии Swagger. */
import bigInt from 'big-integer';
import { Api, TelegramClient } from 'teleproto';
import { StringSession } from 'teleproto/sessions';

/** Создаёт клиент, который использует браузерный WebSocket. */
function createClient({ api_id, api_hash, session }) {
  return new TelegramClient(new StringSession(session), Number(api_id), api_hash, {
    connectionRetries: 1,
    requestRetries: 1,
    autoReconnect: false,
  });
}

/**
 * Преобразует имена полей TL в формат Teleproto, сохраняя строки с длинными числами.
 * @param value - Аргумент из формы.
 * @returns Аргумент для конструктора Teleproto.
 */
function prepare(value) {
  if (Array.isArray(value)) return value.map(prepare);
  if (!value || typeof value !== 'object') {
    if (typeof value === 'number' && Number.isInteger(value) && !Number.isSafeInteger(value)) {
      throw new Error('Use a decimal string for a large integer.');
    }
    return value;
  }
  return Object.fromEntries(Object.entries(value).map(([key, item]) => [
    key.replace(/_([a-z0-9])/g, (_, ch) => ch.toUpperCase()), prepare(item),
  ]));
}

/**
 * Ищет класс запроса по имени TL.
 * @param method - Имя операции из каталога.
 * @returns Класс запроса.
 */
function requestClass(method) {
  const segments = method.split('.');
  const name = segments.pop();
  const scope = segments.length ? Api[segments[0]] : Api;
  const Request = scope?.[name[0].toUpperCase() + name.slice(1)];
  return Request?.classType === 'request' ? Request : undefined;
}

/**
 * Возвращает данные TL в форме, пригодной для сохранения в JSON.
 * @param value - Ответ Teleproto.
 * @returns Данные ответа без потери точности.
 */
function normalize(value) {
  if (typeof value === 'bigint' || bigInt.isInstance(value)) return value.toString();
  if (value instanceof Uint8Array) return value.toString('base64');
  if (Array.isArray(value)) return value.map(normalize);
  if (!value || typeof value !== 'object' || value instanceof Date) return value;
  const entries = Object.entries(value).filter(([key]) => key !== 'originalArgs');
  const data = Object.fromEntries(entries.map(([key, item]) => [
    key.replace(/[A-Z]/g, ch => '_' + ch.toLowerCase()), normalize(item),
  ]));
  return value.className ? { _: value.className, ...data } : data;
}

/**
 * Выполняет подтверждённый вызов напрямую к Telegram.
 * @param credentials - Данные сессии из памяти вкладки.
 * @param method - Имя метода TL.
 * @param fields - Аргументы из предпросмотра.
 * @returns Ответ Telegram.
 */
async function call(credentials, method, fields) {
  const Request = requestClass(method);
  if (!Request) throw new Error('This method is unavailable in Teleproto.');
  const request = new Request(prepare(fields));
  const client = createClient(credentials);
  try {
    await client.connect();
    return normalize(await client.invoke(request));
  } finally {
    await client.destroy();
  }
}

window.mtprotoBrowser = { call, requestClass };
