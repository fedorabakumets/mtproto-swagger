/** @fileoverview Запуск Swagger UI и ограничение тестового вызова одной локальной операцией. */
(() => {
  const demoPath = '/api/users/get-full-user';
  const status = document.getElementById('swagger-status');
  const shortcut = document.getElementById('open-preview');

  /**
   * Включает Try it out только у явной операции чтения профиля.
   * @returns Плагин контейнера операций Swagger UI.
   */
  function executionPlugin() {
    return {
      wrapComponents: {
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
              allowTryItOut: catalogOnly !== true && props.path === demoPath && props.method === 'post',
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
    if (url.origin !== window.location.origin || url.pathname !== demoPath || request.method?.toUpperCase() !== 'POST') {
      throw new Error('В Swagger доступна только локальная проверка чтения профиля.');
    }
    return request;
  }

  /**
   * Загружает схему с локального сервера и подключает поиск и раскрытие методов.
   * @returns Обещание окончания настройки интерфейса.
   */
  async function load() {
    try {
      if (!window.SwaggerUIBundle) throw new Error('Файлы Swagger UI недоступны.');
      const response = await fetch('/openapi.json');
      if (!response.ok) throw new Error('Сервер не вернул OpenAPI JSON.');
      const spec = await response.json();
      const demo = spec.paths?.[demoPath]?.post;
      if (!demo) throw new Error('В спецификации отсутствует операция чтения профиля.');

      const ui = window.SwaggerUIBundle({
        spec,
        dom_id: '#swagger-ui',
        validatorUrl: null,
        filter: true,
        deepLinking: true,
        docExpansion: 'none',
        defaultModelsExpandDepth: -1,
        displayRequestDuration: true,
        supportedSubmitMethods: ['post'],
        requestInterceptor: allowDemoRequest,
        plugins: [executionPlugin],
      });
      shortcut.disabled = false;
      shortcut.addEventListener('click', () => {
        ui.layoutActions.updateFilter(demoPath);
        const tag = demo.tags?.[0];
        if (tag) {
          ui.layoutActions.show(['operations-tag', tag], true);
          ui.layoutActions.show(['operations', tag, demo.operationId], true);
        }
        document.getElementById('swagger-ui').focus();
      });

      status.hidden = true;
    } catch (error) {
      status.dataset.error = 'true';
      status.textContent = 'Не удалось открыть каталог. ' + (error instanceof Error ? error.message : 'Обновите страницу.');
    }
  }

  void load();
})();
