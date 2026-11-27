(() => {
  'use strict';

  const config = window.SHIEROUU_CONFIG || {};

  function setStatus(element, message, state) {
    if (!element) return;
    element.textContent = message;
    element.dataset.state = state || 'info';
  }

  function setupAsyncForm(form, endpoint, successMessage) {
    if (!form) return;
    const status = form.querySelector('[data-form-status]');
    const submit = form.querySelector('button[type="submit"]');
    const originalLabel = submit ? submit.textContent.trim() : 'Submit';

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      if (!form.reportValidity()) return;

      // Honeypot: silently ignore automated submissions without exposing a success claim.
      const honeypot = form.querySelector('[name="_gotcha"]');
      if (honeypot && honeypot.value.trim()) {
        setStatus(status, 'Unable to submit this message. Please try again.', 'error');
        return;
      }

      if (!endpoint || !/^https:\/\/formspree\.io\/f\/[a-zA-Z0-9]+$/.test(endpoint)) {
        setStatus(status, 'This form is not connected yet. The site owner must add its Formspree endpoint in site-config.js.', 'error');
        return;
      }

      if (submit) {
        submit.disabled = true;
        submit.setAttribute('aria-busy', 'true');
        submit.textContent = 'Sending…';
      }
      form.setAttribute('aria-busy', 'true');
      setStatus(status, 'Sending your submission…', 'loading');

      try {
        const response = await fetch(endpoint, {
          method: 'POST',
          body: new FormData(form),
          headers: { Accept: 'application/json' }
        });
        let payload = {};
        try { payload = await response.json(); } catch (_) { /* non-JSON error response */ }

        if (!response.ok) {
          const detail = Array.isArray(payload.errors) ? payload.errors.map(item => item.message).filter(Boolean).join(' ') : '';
          throw new Error(detail || `The service returned an error (${response.status}). Please try again.`);
        }

        form.reset();
        setStatus(status, successMessage, 'success');
      } catch (error) {
        setStatus(status, error.message || 'We could not send your submission. Check your connection and try again.', 'error');
      } finally {
        form.removeAttribute('aria-busy');
        if (submit) {
          submit.disabled = false;
          submit.removeAttribute('aria-busy');
          submit.textContent = originalLabel;
        }
      }
    });
  }

  setupAsyncForm(document.querySelector('[data-contact-form]'), config.contactEndpoint,
    'Your message was sent successfully. Thank you for contacting SHIEROUU.');
  setupAsyncForm(document.querySelector('[data-newsletter-form]'), config.newsletterEndpoint,
    'You are subscribed. Thank you for joining the SHIEROUU list.');

  // Client-side catalogue search. It searches only the product cards currently on the page.
  const search = document.querySelector('[data-product-search]');
  const category = document.querySelector('[data-category-filter]');
  const cards = [...document.querySelectorAll('[data-product-card]')];
  const resultStatus = document.querySelector('[data-search-status]');
  const emptyState = document.querySelector('[data-search-empty]');

  if (search && cards.length) {
    const applyFilters = () => {
      const term = search.value.trim().toLocaleLowerCase();
      const selected = category ? category.value : 'all';
      let visible = 0;
      cards.forEach((card) => {
        const text = (card.dataset.search || card.textContent).toLocaleLowerCase();
        const type = (card.dataset.category || 'all').toLocaleLowerCase();
        const matches = (!term || text.includes(term)) && (selected === 'all' || type === selected);
        card.hidden = !matches;
        if (matches) visible += 1;
      });
      if (resultStatus) resultStatus.textContent = `${visible} ${visible === 1 ? 'product' : 'products'} found`;
      if (emptyState) emptyState.hidden = visible !== 0;
    };
    search.addEventListener('input', applyFilters);
    category?.addEventListener('change', applyFilters);
    applyFilters();
  }
})();
