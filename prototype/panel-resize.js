/** @fileoverview Настройка ширины панели запроса и ответа мышью или клавиатурой. */
{
  const divider = document.getElementById('runner-divider');
  const runner = document.getElementById('method-runner');
  const docs = document.getElementById('method-content');
  const layout = runner.parentElement;
  let drag = null;

  /** Возвращает знак движения к панели документации с учётом направления текста. */
  function inlineDirection() {
    return getComputedStyle(layout).direction === 'rtl' ? -1 : 1;
  }

  /** Измеряет совокупную ширину двух панелей и текущую долю панели запроса. */
  function measurePanels() {
    const trailing = runner.getBoundingClientRect().width + parseFloat(getComputedStyle(runner).marginInlineEnd);
    const total = docs.getBoundingClientRect().width + trailing;
    return { total, percent: trailing / total * 100 };
  }

  /** Устанавливает долю панели запроса в пределах доступной ширины. */
  function setPanelWidth(percent, total) {
    const min = Math.max(30, Math.ceil(240 / total * 100));
    const max = 100 - min;
    const width = Math.max(min, Math.min(max, Math.round(percent)));
    layout.style.setProperty('--docs-width', (100 - width) + 'fr');
    layout.style.setProperty('--runner-width', width + 'fr');
    layout.dataset.resized = '';
    divider.setAttribute('aria-valuemin', min);
    divider.setAttribute('aria-valuemax', max);
    divider.setAttribute('aria-valuenow', width);
  }

  divider.addEventListener('pointerdown', event => {
    if (!event.isPrimary || event.button !== 0) return;
    drag = { ...measurePanels(), x: event.clientX, id: event.pointerId, direction: inlineDirection() };
    divider.setPointerCapture(event.pointerId);
  });
  divider.addEventListener('pointermove', event => {
    if (event.pointerId !== drag?.id) return;
    setPanelWidth(drag.percent + (drag.x - event.clientX) * drag.direction / drag.total * 100, drag.total);
  });
  divider.addEventListener('lostpointercapture', () => { drag = null; });
  divider.addEventListener('keydown', event => {
    const direction = inlineDirection();
    const steps = { ArrowLeft: 4 * direction, ArrowRight: -4 * direction, Home: -100, End: 100 };
    if (!Object.hasOwn(steps, event.key)) return;
    event.preventDefault();
    const { percent, total } = measurePanels();
    setPanelWidth(percent + steps[event.key], total);
  });
}
