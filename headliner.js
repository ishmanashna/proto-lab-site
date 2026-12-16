(() => {
  const featured = document.querySelector('.game--feature');
  const button = document.querySelector('#shuffle-headliner');
  const status = document.querySelector('#headliner-status');
  const cards = [...document.querySelectorAll('.shelf a.game')];
  if (!featured || !button || !status || cards.length < 2) return;

  button.hidden = false;
  button.addEventListener('click', () => {
    const choices = cards.filter(card => card.href !== featured.href);
    const next = choices[Math.floor(Math.random() * choices.length)];
    const title = next.querySelector('h3').textContent;
    featured.setAttribute('href', next.getAttribute('href'));
    featured.setAttribute('aria-label', 'Featured: ' + title);
    featured.querySelector('img').setAttribute('src', next.querySelector('img').getAttribute('src'));
    featured.querySelector('h2').textContent = title;
    for (const selector of ['.genre', '.pitch']) {
      featured.querySelector(selector).textContent = next.querySelector(selector).textContent;
    }
    status.textContent = 'Now featuring ' + title;
  });
})();
