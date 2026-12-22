/**
 * Page check: paste into the browser's JavaScript tool on a front-end page.
 *
 * Pasting it once is enough per page: after resizing, call pageCheck() again. Run it at 390px,
 * 700px and desktop, and on the original design at the same widths, then compare `sections` and
 * `text`. Everything under `problems` should be empty.
 *
 * Images further down the page load only when scrolled to; those are listed as not loaded yet,
 * not as broken.
 */
window.pageCheck = () => {
  const root = document.documentElement;
  const width = root.clientWidth;
  const px = (n) => Math.round(n * 10) / 10;
  const visible = (el) => el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const name = (el) => {
    const cls = typeof el.className === 'string' ? el.className.trim().split(/\s+/).slice(0, 3).join('.') : '';
    return el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (cls ? '.' + cls : '');
  };

  // Elements past the right edge, unless a scrolling or clipping parent contains them.
  const contained = (el) => {
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      if (getComputedStyle(p).overflowX !== 'visible') return true;
    }
    return false;
  };
  const overflow = root.scrollWidth > width
    ? [...document.body.querySelectorAll('*')]
        .filter((el) => visible(el) && el.getBoundingClientRect().right > width + 1 && !contained(el))
        .slice(0, 8).map((el) => `${name(el)} ends at ${px(el.getBoundingClientRect().right)}`)
    : [];

  // Block comments and editor attributes that reached visitors.
  const html = document.body.innerHTML;
  const leaks = [];
  if (/<!-- \/?wp:/.test(html) || /<!-- \/?wp:/.test(document.body.innerText)) leaks.push('block comments (<!-- wp:)');
  if (html.includes('data-acf-inline')) leaks.push('SCF inline editing attributes (data-acf-inline)');
  if (/(?:^|[^\\])u0026/.test(document.body.innerText)) leaks.push('bare u0026');

  const here = location.origin + location.pathname;
  const deadAnchors = [...new Set([...document.querySelectorAll('a[href*="#"]')]
    .filter((a) => a.href.split('#')[0] === here && a.hash.length > 1)
    .map((a) => decodeURIComponent(a.hash.slice(1))))]
    .filter((id) => id !== 'top' && !document.getElementById(id));

  const images = [...document.images];
  const h1 = [...document.querySelectorAll('h1')].filter(visible);

  // One row per top-level section, to compare with the design.
  const main = document.querySelector('main') || document.body;
  let sections = [...main.children];
  while (sections.filter(visible).length === 1) sections = [...sections.find(visible).children];
  sections = [document.querySelector('header'), ...sections, document.querySelector('body > footer, .wp-site-blocks > footer')]
    .filter((el, i, all) => el && visible(el) && all.indexOf(el) === i)
    .map((el) => {
      const box = el.getBoundingClientRect();
      const css = getComputedStyle(el);
      return `${name(el)}: top ${px(box.top + scrollY)}, ${px(box.width)} x ${px(box.height)}, padding ${css.paddingTop} ${css.paddingBottom}`;
    });

  const text = [...document.querySelectorAll('h1, h2, h3')].filter(visible).slice(0, 40).map((el) => {
    const css = getComputedStyle(el);
    return `${el.tagName} ${css.fontSize}/${css.lineHeight} ${css.fontWeight} "${el.textContent.trim().slice(0, 50)}"`;
  });

  return JSON.stringify({
    url: location.href, width,
    problems: {
      overflow: root.scrollWidth > width ? { pageWidth: root.scrollWidth, causedBy: overflow } : [],
      leaks, deadAnchors,
      brokenImages: images.filter((i) => i.complete && !i.naturalWidth && (i.currentSrc || i.src)).map((i) => i.currentSrc || i.src),
      h1: h1.length === 1 ? [] : `${h1.length} visible h1s`,
    },
    imagesNotLoadedYet: images.filter((i) => !i.complete).length,
    sections, text,
  }, null, 1);
};
pageCheck();
