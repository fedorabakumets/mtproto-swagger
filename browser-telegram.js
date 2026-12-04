/** @fileoverview Прямое подключение к Telegram для статической версии Swagger. */
import bigInt from 'big-integer';
import { Api, TelegramClient, WebSocketTransport } from 'teleproto';
import { RPCError } from 'teleproto/errors';
import { StringSession } from 'teleproto/sessions';

/**
 * Проверяет структуру Telethon и Teleproto и восстанавливает заполнение Base64.
 * @param value - Строка сессии из формы.
 * @returns Нормализованная строка или пустое значение.
 */
function normalizeSession(value) {
  const clean = value.replace(/\s/g, '');
  if (!/^1[A-Za-z0-9+/_-]{340,484}={0,2}$/.test(clean)) return '';
  const payload = clean.slice(1).replace(/=+$/, '');
  const padded = payload.padEnd(Math.ceil(payload.length / 4) * 4, '=');
  try {
    const bytes = atob(padded.replace(/-/g, '+').replace(/_/g, '/'));
    const addressLength = bytes.length - 259;
    const nativeLength = bytes.charCodeAt(1) * 256 + bytes.charCodeAt(2);
    const validLength = addressLength === 4 || addressLength === 16 || addressLength === nativeLength + 2;
    if (!validLength || bytes.charCodeAt(0) < 1 || bytes.charCodeAt(0) > 5) return '';
    const session = new StringSession('1' + padded);
    return session.serverAddress && session.port ? '1' + padded : '';
  } catch {
    return '';
  }
}

/**
 * Создаёт клиент и сообщает адреса открытых сокетов Telegram.
 * @param credentials - Данные сессии из памяти вкладки.
 * @param onConnect - Обработчик адреса WebSocket.
 * @returns Клиент Teleproto.
 */
function createClient({ api_id, api_hash, session }, onConnect) {
  const transport = new WebSocketTransport();
  transport.webSocket = (url, protocols) => {
    const socket = new WebSocket(url, protocols);
    socket.addEventListener('open', () => onConnect?.(socket.url), { once: true });
    return socket;
  };
  // Конструктор Teleproto требует хеш, а вызов без входа его не использует.
  const clientHash = api_hash || '0'.repeat(32);
  return new TelegramClient(new StringSession(session || ''), Number(api_id), clientHash, {
    transport,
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
 * @param onConnect - Обработчик адреса открытого WebSocket.
 * @returns Ответ Telegram.
 */
async function call(credentials, method, fields, onConnect) {
  const Request = requestClass(method);
  if (!Request) throw new Error('This method is unavailable in Teleproto.');
  const request = new Request(prepare(fields));
  const client = createClient(credentials, onConnect);
  try {
    await client.connect();
    return normalize(await client.invoke(request));
  } finally {
    await client.destroy();
  }
}

/** Возвращает код Telegram только для ошибок уровня RPC. */
function rpcCode(error) {
  return error instanceof RPCError && Number.isInteger(error.code) ? error.code : null;
}

window.mtprotoBrowser = { call, requestClass, normalizeSession, rpcCode };
