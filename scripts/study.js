'use strict';

const filters = document.getElementById('study-filters');
const controls = Array.from(filters.querySelectorAll('select, input'));
const clear = document.getElementById('clear-filters');
const count = document.getElementById('study-count');
const empty = document.getElementById('study-empty');
const papers = Array.from(document.querySelectorAll('#study-papers li'), row => ({
  row,
  topics: row.dataset.topics.split(' '),
  title: row.querySelector('a').textContent.toLowerCase(),
}));

function filterPapers() {
  const values = Object.fromEntries(controls.map(field => [field.id, field.value]));
  const {topic, conference, year, coverage, q} = values;
  const terms = q.toLowerCase().split(/\s+/).filter(Boolean);
  let matches = 0;
  for (const {row, topics, title} of papers) {
    const show = (!topic || topics.includes(topic))
      && (!conference || conference === row.dataset.conference)
      && (!year || year === row.dataset.year)
      && (!coverage || coverage === row.dataset.coverage)
      && terms.every(term => title.includes(term));
    row.hidden = !show;
    if (show) matches++;
  }
  count.textContent = matches + ' of ' + papers.length + ' papers';
  empty.hidden = matches !== 0;
  clear.disabled = !controls.some(field => field.value);
}

function updateFilters() {
  filterPapers();
  const url = new URL(location.href);
  for (const {id, value} of controls) {
    if (value) url.searchParams.set(id, value);
    else url.searchParams.delete(id);
  }
  if (url.href !== location.href) history.replaceState(null, '', url);
}

function restoreFilters() {
  const params = new URLSearchParams(location.search);
  for (const field of controls) {
    field.value = params.get(field.id) || '';
    if (field.selectedIndex === -1) field.value = '';
  }
  filterPapers();
}

filters.addEventListener('input', updateFilters);
clear.addEventListener('click', () => {
  for (const field of controls) field.value = '';
  updateFilters();
  controls[0].focus();
});
window.addEventListener('popstate', restoreFilters);
window.addEventListener('pageshow', event => {
  if (event.persisted) restoreFilters();
});
restoreFilters();
filters.hidden = clear.hidden = false;
