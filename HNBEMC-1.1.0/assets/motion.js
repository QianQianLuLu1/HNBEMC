'use strict';
(() => {
  const reducedQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  const cache = new Map();
  const dialogOpeners = new WeakMap();
  const dialogSerials = new WeakMap();
  const swapSerials = new WeakMap();
  const busyCounts = new WeakMap();
  let transitionSerial = 0;
  let currentDestination = null;
  const reduced = () => reducedQuery.matches;
  const duration = (value, fallback=280) => reduced() ? 0 : (Number(value) || fallback);
  const nextFrame = () => new Promise(resolve => requestAnimationFrame(() => resolve()));
  const settle = promise => Promise.resolve(promise).catch(() => undefined);

  function animate(node, keyframes, options={}) {
    if (!node || reduced() || typeof node.animate !== 'function') return Promise.resolve();
    const animation = node.animate(keyframes, {
      duration: duration(options.duration, 280),
      easing: options.easing || 'cubic-bezier(.22,.8,.22,1)',
      fill: options.fill || 'both',
      ...options
    });
    return settle(animation.finished);
  }

  function preload(source) {
    if (!source) return Promise.reject(new Error('Missing image source'));
    if (cache.has(source)) return cache.get(source);
    const promise = new Promise((resolve, reject) => {
      const image = new Image();
      image.decoding = 'async';
      image.onload = () => {
        const decoded = typeof image.decode === 'function' ? image.decode() : Promise.resolve();
        settle(decoded).then(() => resolve(image), () => resolve(image));
      };
      image.onerror = () => reject(new Error('Unable to load '+source));
      image.src = source;
    });
    cache.set(source, promise);
    promise.then(() => {
      window.setTimeout(() => {
        if (cache.get(source) === promise) cache.delete(source);
      }, 5000);
    }, () => cache.delete(source));
    return promise;
  }

  function busy(node, value, label) {
    if (!node) return;
    const root = node.nodeType === 1 ? node : null;
    if (!root) return;
    const count = busyCounts.get(root) || 0;
    const next = value ? count + 1 : Math.max(0, count - 1);
    busyCounts.set(root, next);
    const active = next > 0;
    root.setAttribute('aria-busy', String(active));
    root.classList.toggle('motion-swap-busy', active);
    let status = root.querySelector(':scope > .motion-status');
    if (value && label) {
      if (!status) {
        status = document.createElement('span');
        status.className = 'motion-status';
        status.setAttribute('role', 'status');
        root.append(status);
      }
      status.textContent = label;
      status.removeAttribute('data-motion-error');
      status.hidden = false;
    } else if (status && !active) {
      status.hidden = true;
    }
  }

  async function swapImage(target, source, options={}) {
    if (!target || !source || target.getAttribute('src') === source) return true;
    const serial = (swapSerials.get(target) || 0) + 1;
    swapSerials.set(target, serial);
    const host = options.busyTarget || target.parentElement;
    busy(host, true, options.loadingLabel || '正在读取图像…');
    try {
      await preload(source);
      if (!target.isConnected || swapSerials.get(target) !== serial) {
        busy(host, false);
        return false;
      }
      const old = target.getAttribute('src');
      const parent = target.parentElement;
      let ghost = null;
      if (!reduced() && old && parent) {
        ghost = target.cloneNode(false);
        ghost.removeAttribute('id');
        ghost.setAttribute('aria-hidden', 'true');
        ghost.classList.add('motion-swap-old');
        parent.insertBefore(ghost, target);
      }
      target.src = source;
      if (options.alt != null) target.alt = options.alt;
      if (!ghost) {
        if (swapSerials.get(target) === serial) busy(host, false);
        return true;
      }
      await nextFrame();
      if (swapSerials.get(target) !== serial) {
        ghost.remove();
        busy(host, false);
        return false;
      }
      const previousOpacity = target.style.opacity;
      target.style.opacity = '0';
      await Promise.all([
        animate(target, [{opacity:0}, {opacity:1}], {duration: options.duration || 420}),
        animate(ghost, [{opacity:1}, {opacity:0}], {duration: options.duration || 420})
      ]);
      const current = swapSerials.get(target) === serial;
      if (current) target.style.opacity = previousOpacity;
      ghost.remove();
      busy(host, false);
      return current;
    } catch (error) {
      if (swapSerials.get(target) !== serial) {
        busy(host, false);
        return false;
      }
      busy(host, false);
      const status = host && host.querySelector(':scope > .motion-status');
      if (status) {
        status.hidden = false;
        status.dataset.motionError = 'true';
        status.textContent = options.errorLabel || '图像读取失败，请确认工程目录完整。';
      }
      return false;
    }
  }

  function prefetch(sources) {
    const list = Array.isArray(sources) ? sources : [sources];
    const run = () => list.filter(Boolean).forEach(source => preload(source).catch(() => undefined));
    if ('requestIdleCallback' in window) window.requestIdleCallback(run, {timeout: 900});
    else window.setTimeout(run, 80);
  }

  async function transitionPage({from, to, focusTarget, top=true}={}) {
    const serial = ++transitionSerial;
    currentDestination = to || null;
    if (!to || from === to) {
      if (to) {
        to.hidden = false;
        to.setAttribute('aria-hidden', 'false');
        focusTarget?.focus?.({preventScroll:true});
      }
      if (top) window.scrollTo({top:0, behavior: reduced() ? 'auto' : 'smooth'});
      return serial;
    }
    to.hidden = false;
    to.setAttribute('aria-hidden', 'false');
    to.classList.remove('motion-page-entering');
    if (from) {
      from.classList.remove('motion-page-entering');
      from.classList.add('motion-page-leaving');
      await animate(from, [{opacity:1, transform:'translate3d(0,0,0) scale(1)'}, {opacity:0, transform:'translate3d(0,-10px,0) scale(.992)'}], {duration:320, easing:'cubic-bezier(.4,0,1,1)'});
      if (serial !== transitionSerial) {
        from.classList.remove('motion-page-leaving');
        if (from !== currentDestination) {
          from.hidden = true;
          from.setAttribute('aria-hidden', 'true');
        }
        return serial;
      }
      from.hidden = true;
      from.setAttribute('aria-hidden', 'true');
      from.classList.remove('motion-page-leaving');
    }
    await nextFrame();
    if (serial !== transitionSerial) {
      to.classList.remove('motion-page-entering');
      if (to !== currentDestination) {
        to.hidden = true;
        to.setAttribute('aria-hidden', 'true');
      }
      return serial;
    }
    to.classList.add('motion-page-entering');
    await animate(to, [{opacity:0, transform:'translate3d(0,18px,0) scale(.985)'}, {opacity:1, transform:'none'}], {duration:520});
    to.classList.remove('motion-page-entering');
    if (serial !== transitionSerial) return serial;
    focusTarget?.focus?.({preventScroll:true});
    if (top) window.scrollTo({top:0, behavior: reduced() ? 'auto' : 'smooth'});
    return serial;
  }

  function rememberOpener(dialog, opener) {
    if (dialog && opener && opener !== dialog) dialogOpeners.set(dialog, opener);
  }

  async function openDialog(dialog, {opener, focus}={}) {
    if (!dialog) return;
    const serial = (dialogSerials.get(dialog) || 0) + 1;
    dialogSerials.set(dialog, serial);
    rememberOpener(dialog, opener || document.activeElement);
    if (!dialog.open) dialog.showModal();
    dialog.classList.remove('motion-dialog-closing');
    dialog.classList.add('motion-dialog-open');
    const content = focus || dialog.querySelector('button, [tabindex]:not([tabindex="-1"])');
    await nextFrame();
    await animate(dialog, [{opacity:0, transform:'translate3d(0,18px,0) scale(.975)'}, {opacity:1, transform:'none'}], {duration:360});
    if (dialogSerials.get(dialog) !== serial || !dialog.open) return;
    content?.focus?.({preventScroll:true});
  }

  async function closeDialog(dialog, {restoreFocus=true}={}) {
    if (!dialog || !dialog.open) return;
    const serial = (dialogSerials.get(dialog) || 0) + 1;
    dialogSerials.set(dialog, serial);
    dialog.classList.add('motion-dialog-closing');
    await animate(dialog, [{opacity:1, transform:'none'}, {opacity:0, transform:'translate3d(0,10px,0) scale(.985)'}], {duration:180, easing:'cubic-bezier(.4,0,1,1)'});
    if (dialogSerials.get(dialog) !== serial) return;
    if (dialog.open) dialog.close();
    dialog.classList.remove('motion-dialog-open', 'motion-dialog-closing');
    if (restoreFocus) restoreDialogFocus(dialog);
  }

  function restoreDialogFocus(dialog) {
    const opener = dialogOpeners.get(dialog);
    dialogOpeners.delete(dialog);
    if (opener && opener.isConnected && typeof opener.focus === 'function') opener.focus({preventScroll:true});
  }

  function forgetDialogOpener(dialog) {
    if (dialog) dialogOpeners.delete(dialog);
  }

  function installDialog(dialog) {
    if (!dialog || dialog.dataset.motionInstalled) return;
    dialog.dataset.motionInstalled = 'true';
    dialog.addEventListener('close', () => {
      dialog.classList.remove('motion-dialog-open', 'motion-dialog-closing');
      restoreDialogFocus(dialog);
    });
  }

  reducedQuery.addEventListener?.('change', () => document.documentElement.classList.toggle('motion-reduced', reduced()));
  document.documentElement.classList.toggle('motion-reduced', reduced());
  window.campusMotion = {reduced, animate, preload, swapImage, prefetch, busy, transitionPage, openDialog, closeDialog, restoreDialogFocus, forgetDialogOpener, installDialog};
})();
