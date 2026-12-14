'use strict';
const field = document.getElementById('query');
const edition = document.getElementById('edition');
const issue = document.getElementById('issue');
const rows = document.querySelectorAll('.results [data-terms]');
const count = document.getElementById('matches');
const catalog = document.getElementById('catalog');
const study = document.getElementById('study');
const notes = document.querySelectorAll('#study [data-terms]');
const papers = document.querySelectorAll('#catalog [data-terms]');
function matcher(term) {
  // A query for v1 must not also match v10, or 32.6 within 132.6.
  if (/^[a-z]*\d+(?:\.\d+)+[a-z0-9]*$/.test(term)) {
    const literal = new RegExp('(?:^|[^0-9])' + term.replaceAll('.', '\\.') + '(?![0-9])');
    return text => literal.test(text);
  }
  return text => text.includes(term);
}
function filterRows(entries, checks) {
  let hits = 0;
  for (const row of entries) {
    const inScope = edition.value === 'all' ||
      (edition.value ? row.dataset.edition === edition.value : !row.hasAttribute('data-archived'));
    const text = row.dataset.terms;
    const matches = inScope && checks.every(test => test(text));
    const archive = edition.value && row.dataset.archive;
    const historical = inScope && !matches && archive && checks.every(test => test(text + ' ' + archive));
    row.hidden = !matches && !historical;
    if (row.dataset.archive) row.querySelector('.history-match').hidden = !historical;
    if (!row.hidden) hits += 1;
  }
  return hits;
}
function update() {
  issue.hidden = !edition.value || edition.value === 'all';
  if (!issue.hidden) issue.href = '../' + edition.value + '/';
  const checks = field.value.toLowerCase().trim().split(/\s+/u).filter(Boolean).map(matcher);
  const hits = filterRows(rows, checks);
  count.textContent = hits + (hits === 1 ? ' matching digest entry' : ' matching digest entries');
  const found = filterRows(notes, checks);
  if (study) {
    document.getElementById('study-count').textContent = found;
    study.hidden = found === 0;
    study.open = checks.length > 0 && found > 0 && !hits;
  }
  if (catalog) {
    const matches = filterRows(papers, checks);
    document.getElementById('paper-count').textContent = matches;
    catalog.hidden = matches === 0;
    if (!checks.length || !matches) catalog.open = false;
    else catalog.open = !hits && !found;
  }
}
function restore() {
  const params = new URLSearchParams(location.search);
  field.value = params.get('q') || '';
  edition.value = params.get('edition') || '';
  if (edition.selectedIndex === -1) edition.value = '';
  update();
}
function change() {
  update();
  const url = new URL(location.href);
  for (const [key, value] of [['q', field.value], ['edition', edition.value]]) {
    if (value) url.searchParams.set(key, value);
    else url.searchParams.delete(key);
  }
  history.replaceState(null, '', url);
}
field.addEventListener('input', change);
edition.addEventListener('change', change);
window.addEventListener('popstate', restore);
restore();
document.querySelector('.scope').hidden = false;
