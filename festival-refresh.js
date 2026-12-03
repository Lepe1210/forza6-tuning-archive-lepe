/* Let readers see the latest sheet mirror between GitHub Pages deployments. */
(async () => {
  const published = document.querySelector('#festival-picks');
  if (!published) return;
  const allowedTags = new Set(['ARTICLE', 'DIV', 'H2', 'H3', 'P', 'SECTION', 'SMALL', 'SPAN', 'STRONG']);
  function copy(node, target) {
    if (node.nodeType === Node.TEXT_NODE) {
      target.append(document.createTextNode(node.textContent));
    } else if (allowedTags.has(node.tagName)) {
      const safe = document.createElement(node.tagName.toLowerCase());
      for (const name of ['class', 'id', 'aria-labelledby', 'data-i18n-content']) {
        if (node.hasAttribute(name)) safe.setAttribute(name, node.getAttribute(name));
      }
      node.childNodes.forEach(child => copy(child, safe));
      target.append(safe);
    }
  }

  try {
    const response = await fetch(
      'https://raw.githubusercontent.com/Lepe1210/forza6-tuning-archive-lepe/main/festival.html',
      {cache: 'no-cache', signal: AbortSignal.timeout(6000)}
    );
    if (!response.ok) return;
    const snapshot = new DOMParser().parseFromString(await response.text(), 'text/html');
    const incoming = snapshot.querySelector('#festival-picks');
    const version = incoming?.dataset.festivalVersion;
    if (!/^[0-9a-f]{64}$/.test(version ?? '') || version === published.dataset.festivalVersion) return;

    const content = document.createDocumentFragment();
    incoming.childNodes.forEach(node => copy(node, content));
    published.replaceChildren(content);
    published.dataset.festivalVersion = version;
  } catch {
    // The deployed HTML already shows its publication week.
  }
})();
