/** @fileoverview Запуск Swagger UI и ограничение тестового вызова одной локальной операцией. */
(() => {
  const demoPath = '/api/users/get-full-user';
  const status = document.getElementById('swagger-status');
  const shortcut = document.getElementById('open-preview');

  const languageSelect = document.getElementById('language-select');
  const query = new URL(location.href).searchParams;
  const requested = query.get('lang');
  // Статическая страница открывает собственный метод во встроенном Swagger.
  const embeddedMethod = window.mtprotoBrowser ? query.get('embed') : null;
  const language = Array.from(languageSelect.options).some(option => option.value === requested) ? requested : document.documentElement.lang;
  const english = language !== 'ru';
  let ui = {};
  const specUrl = '/openapi.json?lang=' + language;
  let tagLabels = {};
  const labels = {
    Parameters: 'Параметры', Responses: 'Ответы', 'Request body': 'Тело запроса',
    'No parameters': 'Без параметров', 'Example Value': 'Пример', Schema: 'Схема',
    Name: 'Имя', Description: 'Описание', Code: 'Код', Links: 'Ссылки', 'No links': 'Нет ссылок',
    'Media type': 'Формат данных', 'Try it out': 'Попробовать', Execute: 'Выполнить',
    Cancel: 'Отмена', Clear: 'Очистить', required: 'обязательно', Models: 'Модели',
    'Server response': 'Ответ сервера', 'Response body': 'Тело ответа',
    'Response headers': 'Заголовки ответа', 'Request URL': 'URL запроса',
    'Filter by tag': 'Поиск по категории или методу', 'Filter by tag or path': 'Поиск по категории или методу',
    'Find more details': 'Подробнее', 'Controls Accept header.': 'Задаёт заголовок Accept.',
    Download: 'Скачать', Undocumented: 'Вне спецификации', Duration: 'Время запроса',
  };

  /**
   * Подписывает элементы шапки и связывает кнопки с языком страницы.
   */
  function setupLanguage() {
    if (embeddedMethod) {
      document.body.dataset.embeddedMethod = '';
      const robots = document.createElement('meta');
      robots.name = 'robots';
      robots.content = 'noindex';
      document.head.append(robots);
    }
    document.documentElement.lang = language;
    const masthead = document.querySelector('.masthead');
    new ResizeObserver(() => {
      document.documentElement.style.setProperty('--masthead-offset', (masthead.offsetHeight + 12) + 'px');
    }).observe(masthead);
    document.getElementById('openapi-link').href = specUrl;
    languageSelect.value = language;
    document.documentElement.dir = ['ar', 'arz', 'ur'].includes(language) ? 'rtl' : 'ltr';
    languageSelect.addEventListener('change', () => {
      const page = new URL(location.href);
      const [category, operation] = page.hash.slice(2).split('/');
      if (page.hash.startsWith('#/')) {
        const canonical = Object.keys(tagLabels).find(tag => encodeURIComponent(tagLabels[tag]) === category);
        if (canonical) page.hash = '#/' + encodeURIComponent(canonical) + (operation ? '/' + operation : '');
      }
      // Статическая версия открывает HTML выбранного языка до запуска Swagger.
      if (document.documentElement.hasAttribute('data-static-catalog') && !embeddedMethod) {
        const file = languageSelect.value === 'ru' ? './' : './index-' + languageSelect.value + '.html';
        page.pathname = new URL(file, page).pathname;
        page.searchParams.delete('lang');
      } else {
        page.searchParams.set('lang', languageSelect.value);
      }
      location.assign(page.href);
    });
    if (!english) return;
    document.title = 'Telegram MTProto methods';
    document.querySelector('.skip-link').textContent = 'Skip to methods';
    document.querySelector('nav').setAttribute('aria-label', 'Documentation sources');
    // Подписи поддержки проекта следуют языку навигации.
    document.getElementById('github-star').textContent = 'Star on GitHub ↗';
    document.querySelector('.project-support').textContent = 'GitHub stars help other developers discover the project.';
    document.getElementById('official-link').textContent = 'Telegram documentation ↗';
    document.getElementById('page-title').textContent = 'Telegram Client API';
    document.querySelector('.intro > p').textContent = 'OpenAPI reference for the Telegram client API. Browse methods by category to see arguments, response types, RPC errors and links to the official documentation.';
    shortcut.firstChild.textContent = 'Open ';
    document.querySelector('.intro-actions p').textContent = 'Click Try it out, then Execute. By default, the server returns a demo profile without connecting to Telegram.';
    status.textContent = 'Loading methods…';
    document.getElementById('swagger-ui').setAttribute('aria-label', 'MTProto reference');
  }

  /**
   * Переводит служебные подписи компонентов Swagger после их отрисовки.
   */
  function localizeSwagger() {
    const root = document.getElementById('swagger-ui');
    const selector = 'h3,h4,h5,th,button,label,.model-example li,.response-col_links,.parameter__name span,.opblock-external-docs-wrapper p,.opblock-external-docs-wrapper h4,.opblock-section-header span,.opblock-description-wrapper p';
    const observer = new MutationObserver(() => {
      for (const element of root.querySelectorAll(selector)) {
        for (const node of element.childNodes) {
          if (node.nodeType !== Node.TEXT_NODE) continue;
          const original = node.textContent.trim();
          if (Object.hasOwn(labels, original)) node.textContent = node.textContent.replace(original, labels[original]);
        }
      }
      const filter = root.querySelector('.operation-filter-input');
      if (filter && Object.hasOwn(labels, filter.placeholder)) filter.placeholder = labels[filter.placeholder];
      for (const empty of root.querySelectorAll('.parameters-container p')) {
        if (Object.hasOwn(labels, empty.textContent.trim())) empty.textContent = labels[empty.textContent.trim()];
      }
    });
    observer.observe(root, { childList: true, subtree: true, characterData: true });
  }

  /**
   * Локализует служебные подписи интерфейса и вновь открываемых диалогов.
   * @param dictionary - Словарь фраз интерфейса.
   */
  function applyInterfaceLanguage(dictionary) {
    const selector = 'h1,h2,h3,h4,h5,p,th,button,option,label,span,a,.response-col_links,input,select,nav,[aria-label]';
    const translated = new WeakMap();
    const raw = value => {
      const text = value.trim();
      const prefix = text.startsWith('🔑 ') ? '🔑 ' : '';
      const word = text.slice(prefix.length);
      return Object.hasOwn(dictionary, word) ? value.replace(text, prefix + dictionary[word]) : value;
    };
    const update = () => {
      for (const element of document.body.querySelectorAll(selector)) {
        if (element.closest('pre,code,#language-select option')) continue;
        for (const node of element.childNodes) {
          if (node.nodeType !== Node.TEXT_NODE || translated.get(node) === node.textContent) continue;
          const original = node.textContent;
          const next = raw(original);
          translated.set(node, next);
          if (next !== original) node.textContent = next;
        }
        for (const attribute of ['placeholder', 'aria-label', 'title']) {
          const value = element.getAttribute(attribute);
          if (value) {
            const next = raw(value);
            if (next !== value) element.setAttribute(attribute, next);
          }
        }
      }
    };
    update();
    new MutationObserver(update).observe(document.body, { childList: true, subtree: true, characterData: true });
  }

  /**
   * Восстанавливает категорию открытого метода после смены языка.
   * @param spec - Локализованная спецификация.
   */
  function localizeDeepLink(spec) {
    if (!location.hash.startsWith('#/')) return;
    const [category, operation] = location.hash.slice(2).split('/');
    try {
      const current = decodeURIComponent(category);
      const method = operation && decodeURIComponent(operation);
      const tag = Object.values(spec.paths).find(route => route.post.operationId === method)?.post.tags[0]
        ?? spec['x-tag-labels']?.[current];
      if (tag && tag !== current) history.replaceState(null, '', '#/' + encodeURIComponent(tag) + (operation ? '/' + operation : ''));
    } catch (error) {
      if (!(error instanceof URIError)) throw error;
    }
  }

  /**
   * Включает штатную кнопку для операций, доступных в выбранном режиме.
   * @returns Плагин контейнера операций Swagger UI.
   */
  function executionPlugin(system) {
    return {
      wrapComponents: {
        /** Оставляет заголовок страницы единственным H1, исключая скрытый заголовок Swagger. */
        InfoContainer: () => () => null,
        liveResponse: (Original) => class MtprotoLiveResponse extends Original {
          /** Отображает ответ MTProto штатным компонентом JSON без полей HTTP. */
          render() {
            const { response, getComponent, getConfigs } = this.props;
            const mtproto = response.get('mtproto');
            if (!mtproto) return super.render();

            const element = system.React.createElement;
            const ResponseBody = getComponent('responseBody');
            const HighlightCode = getComponent('HighlightCode', true);
            const addresses = mtproto.get('addresses').join('\n');
            const rpcCode = mtproto.get('rpcCode');
            const body = element(ResponseBody, {
              content: mtproto.get('body'), contentType: 'application/json', getComponent, getConfigs,
            });
            // Код RPC есть только у ошибки, которую вернул Telegram.
            const label = mtproto.get('ok') ? (english ? 'Telegram response' : 'Ответ Telegram')
              : rpcCode == null ? (english ? 'Client error' : 'Ошибка клиента')
                : (english ? 'Telegram RPC error' : 'Ошибка Telegram');

            return element('div', { className: 'mtproto-live-response', tabIndex: -1 },
              element('h4', null, english ? 'Request' : 'Запрос'),
              element(HighlightCode, {
                language: 'json', canCopy: true,
              }, mtproto.get('request')),
              addresses && element('div', { className: 'request-url' },
                element('h4', null, english ? 'Connection URL (WSS)' : 'Адрес подключения (WSS)'),
                element('pre', { className: 'microlight' }, addresses)),
              element('h4', null, label),
              rpcCode == null ? body : element('table', { className: 'responses-table live-responses-table' },
                element('colgroup', null, element('col', { className: 'mtproto-code-column' }), element('col')),
                element('thead', null, element('tr', { className: 'responses-header' },
                  element('th', { scope: 'col', className: 'col_header response-col_status' }, english ? 'RPC code' : 'Код RPC'),
                  element('th', { scope: 'col', className: 'col_header response-col_description' }, english ? 'Details' : 'Подробности'))),
                element('tbody', null, element('tr', { className: 'response' },
                  element('td', { className: 'response-col_status' }, rpcCode,
                    mtproto.get('undocumented') && element('div', null,
                      element('i', null, english ? 'Undocumented' : 'Вне спецификации'))),
                  element('td', { className: 'response-col_description' }, body)))));
          }
        },
        OperationContainer: (Original) => class ProfileOperationContainer extends Original {
          /**
           * Сохраняет отображение состояния Swagger и ограничивает кнопку запуска.
           * @param state - Состояние Swagger UI.
           * @param props - Метаданные операции.
           * @returns Свойства исходного контейнера операции.
           */
          mapStateToProps(state, props) {
            const catalogOnly = props.op?.getIn(['operation', 'x-catalog-only']);
            return Original.prototype.mapStateToProps(state, {
              ...props,
              allowTryItOut: props.method === 'post' && (
                window.mtprotoBrowser ? Boolean(props.op?.getIn(['operation', 'operationId'])) : catalogOnly !== true && props.path === demoPath
              ),
            });
          }
        },
      },
    };
  }

  /**
   * Не разрешает Swagger исполнять другие операции или обращаться к внешним адресам.
   * @param request - HTTP-запрос, подготовленный Swagger UI.
   * @returns Разрешённый запрос чтения профиля.
   */
  function allowDemoRequest(request) {
    const url = new URL(request.url, window.location.origin);
    if (window.mtprotoBrowser || url.origin !== window.location.origin || url.pathname !== demoPath || request.method?.toUpperCase() !== 'POST') {
      throw new Error('В Swagger доступна только локальная проверка чтения профиля.');
    }
    return request;
  }

  /**
   * Показывает версии и число методов из загруженной спецификации.
   * @param spec - Локализованная спецификация OpenAPI.
   */
  function showCatalogMetadata(spec) {
    const meta = document.getElementById('catalog-meta');
    // Русский статический каталог уже содержит итоговые данные в HTML.
    if (!english && meta.hasAttribute('data-prebuilt')) return;
    const count = Object.keys(spec.paths).length;
    const methods = english ? (count === 1 ? 'method' : 'methods')
      : { one: 'метод', few: 'метода', many: 'методов', other: 'методов' }[new Intl.PluralRules('ru').select(count)];
    const items = [count + ' ' + (ui[methods] ?? methods)];
    if (Number.isInteger(spec['x-telegram-layer'])) {
      items.unshift((english ? (ui['TL Layer'] ?? 'TL Layer') + ' ' : 'Слой TL ') + spec['x-telegram-layer']);
    }
    meta.textContent = items.join(' · ');
    meta.hidden = false;
    if (window.mtprotoBrowser) {
      const title = 'Telegram Client API Swagger — OpenAPI {version} · {count} methods';
      const localizedTitle = english ? (ui[title] ?? title)
        : 'Telegram Client API Swagger — OpenAPI {version} для {count} ' + methods;
      document.getElementById('page-title').textContent = localizedTitle
        .replace('{version}', spec.openapi).replace('{count}', count);
      const description = document.querySelector('.intro > p');
      const detail = 'Interactive reference for the Telegram Client API ({catalog}). Browse methods by topic to see parameter types, required fields, response schemas and codes, and links to official documentation. Use Try it out to edit and run requests on this page.';
      const localizedDetail = english ? (ui[detail] ?? detail)
        : 'Интерактивная документация клиентского API Telegram ({catalog}). Методы сгруппированы по темам. В карточках указаны типы параметров, обязательные поля, схемы и коды ответов и ссылки на официальную документацию. Нажмите «Попробовать», чтобы заполнить параметры и выполнить запрос на странице.';
      const summary = document.createElement('strong');
      summary.textContent = items.slice().reverse().join(' · ');
      const [before, after] = localizedDetail.split('{catalog}');
      description.replaceChildren(before, summary, after);
    }
  }

  /** Переносит ссылки на страницы методов под интерактивный каталог, когда Swagger готов. */
  function moveCatalogPreview() {
    const preview = document.getElementById('catalog-preview');
    if (!preview) return;
    const root = document.getElementById('swagger-ui');
    const observer = new MutationObserver(() => {
      if (!root.querySelector('.opblock-tag')) return;
      observer.disconnect();
      document.querySelector('.skip-link').setAttribute('href', '#swagger-ui');
      if (preview.contains(document.activeElement)) root.focus({ preventScroll: true });
      const directory = document.createElement('details');
      const heading = document.createElement('summary');
      heading.textContent = preview.getAttribute('aria-label');
      directory.append(heading);
      root.after(directory);
      directory.append(preview);
    });
    observer.observe(root, { childList: true, subtree: true });
  }

  /**
   * Загружает схему с локального сервера и подключает поиск и раскрытие методов.
   * @returns Обещание окончания настройки интерфейса.
   */
  async function load() {
    try {
      if (!window.SwaggerUIBundle) throw new Error('Файлы Swagger UI недоступны.');
      const [response, locale] = await Promise.all([
        fetch(specUrl),
        language !== 'en' && language !== 'ru' ? fetch('/locale.json?lang=' + encodeURIComponent(language)) : null,
      ]);
      if (locale?.ok) {
        ui = await locale.json();
        applyInterfaceLanguage(ui);
      }
      if (!response.ok) throw new Error('Сервер не вернул OpenAPI JSON.');
      const spec = await response.json();
      showCatalogMetadata(spec);
      const demo = spec.paths?.[demoPath]?.post;
      if (!demo) throw new Error('В спецификации отсутствует операция чтения профиля.');
      if (embeddedMethod) {
        const path = '/catalog/' + embeddedMethod;
        if (!Object.hasOwn(spec.paths, path)) throw new Error('Метод отсутствует в каталоге.');
        spec.paths = { [path]: spec.paths[path] };
        spec.tags = spec.tags.filter(tag => spec.paths[path].post.tags.includes(tag.name));
      }

      tagLabels = spec['x-tag-labels'] ?? {};
      localizeDeepLink(spec);
      if (!english) localizeSwagger();
      moveCatalogPreview();
      const swagger = window.SwaggerUIBundle({
        spec,
        dom_id: '#swagger-ui',
        validatorUrl: null,
        filter: !embeddedMethod,
        deepLinking: true,
        docExpansion: embeddedMethod ? 'full' : 'none',
        defaultModelsExpandDepth: -1,
        displayRequestDuration: true,
        supportedSubmitMethods: ['post'],
        requestInterceptor: allowDemoRequest,
        plugins: [executionPlugin],
      });
      // Записывает результат в ту же карточку, которую использует штатный Execute.
      if (window.mtprotoBrowser) {
        window.showSwaggerMtprotoResponse = ({ request, addresses, ok, rpcCode, data }) => {
          const path = '/catalog/' + request.method;
          const errors = spec.paths[path]?.post['x-telegram-rpc-errors'] ?? [];
          const rpcName = typeof data.error === 'string' ? data.error : '';
          const documented = errors.includes(rpcName) || errors.includes(rpcName.replace(/_\d+$/, '_X'));
          swagger.specActions.setResponse(path, 'post', {
            mtproto: {
              request: JSON.stringify(request, null, 2),
              addresses,
              ok,
              rpcCode,
              undocumented: rpcCode != null && !documented,
              body: JSON.stringify(data, null, 2),
            },
          });
        };
      }
      shortcut.disabled = false;
      shortcut.addEventListener('click', () => {
        swagger.layoutActions.updateFilter(demoPath);
        const tag = demo.tags?.[0];
        if (tag) {
          swagger.layoutActions.show(['operations-tag', tag], true);
          swagger.layoutActions.show(['operations', tag, demo.operationId], true);
        }
        document.getElementById('swagger-ui').focus();
      });

      status.hidden = true;
    } catch (error) {
      status.dataset.error = 'true';
      status.textContent = english ? 'Could not load the catalog. Reload the page to retry.' : 'Не удалось открыть каталог. ' + (error instanceof Error ? error.message : 'Обновите страницу.');

    }
  }

  setupLanguage();
  void load();
})();
