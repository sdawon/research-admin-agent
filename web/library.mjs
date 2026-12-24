const groupNames = ['공통 법령·기준', '부처·청 사업 기준', '부처 정책연구용역 기준', '수행기관 기준'];

export function libraryPath(id, extension) {
  return `data/library/${encodeURIComponent(id)}/document.${extension}`;
}

export function searchDocument(document, query) {
  const entries = [
    ...document.articles.map(article => ({title: `${article.id} ${article.title}`, lines: article.paragraphs})),
    ...document.supplements.map(supplement => ({title: supplement.heading, lines: supplement.paragraphs})),
    ...document.attachments.map(attachment => ({
      title: attachment.title,
      lines: attachment.paragraphs ?? attachment.pages?.filter(Boolean) ?? [],
      source_url: attachment.pdf_url || attachment.hwp_url,
      status: attachment.status,
    })),
  ];
  const needle = query.trim().toLowerCase();
  return entries.filter(entry => [entry.title, ...entry.lines].join('\n').toLowerCase().includes(needle));
}

export function setupLibrary(index, fetchJson, escapeHtml, sourceLink) {
  const select = document.querySelector('#library-document');
  const search = document.querySelector('#library-search');
  const documentInfo = document.querySelector('#library-info');
  const results = document.querySelector('#library-results');
  const cache = new Map();
  let request = 0;

  for (const name of groupNames) {
    const group = document.createElement('optgroup');
    group.label = name;
    for (const item of index.documents.filter(doc => doc.group === name)) {
      group.append(new Option(`${item.title} · ${item.effective_from}`, item.id));
    }
    if (group.children.length) select.append(group);
  }

  const coverage = index.ministries;
  const covered = new Set(index.documents.map(doc => doc.ministry).filter(Boolean));
  document.querySelector('#library-ministries').innerHTML = `
    <p>${escapeHtml(coverage.source_article)} 기준 ${coverage.ministries.length}개 부 · 시행 ${escapeHtml(coverage.effective_from)} ${sourceLink(coverage.source_url)}</p>
    <p>공식 자료 등록 ${coverage.ministries.filter(name => covered.has(name)).length}/${coverage.ministries.length}개 부</p>
    <ul>${coverage.ministries.map(name => {
      const documents = index.documents.filter(doc => doc.ministry === name);
      const links = documents.map(doc => {
        const kind = doc.group === '부처 정책연구용역 기준' ? '정책연구용역' : 'R&D·특수사업';
        return `<li><span class="tag">${kind}</span>${escapeHtml(doc.title)} · ${escapeHtml(doc.effective_from)} ${sourceLink(doc.source_url)}</li>`;
      }).join('');
      return `<li><strong>${escapeHtml(name)}</strong>${links ? `<ul>${links}</ul>` : ' · 문서 미수집'}</li>`;
    }).join('')}</ul>`;
  document.querySelector('#library-pending').innerHTML = index.pending.length ? `
    <p>원문 확보 필요</p><ul>${index.pending.map(item => `<li>${escapeHtml(item.title)} ${sourceLink(item.source_url)}</li>`).join('')}</ul>` : '';

  async function render() {
    const current = ++request;
    const item = index.documents.find(doc => doc.id === select.value);
    if (!item) {
      documentInfo.textContent = '';
      results.textContent = '등록된 문서를 선택하면 조문, 부칙과 별표를 볼 수 있습니다.';
      return;
    }
    const filename = escapeHtml(`${item.title} ${item.effective_from}`);
    documentInfo.innerHTML = `<p>${escapeHtml(item.issuer)} · ${escapeHtml(item.version)} · 시행 ${escapeHtml(item.effective_from)} ${sourceLink(item.source_url)}</p>
      <p><a href="${libraryPath(item.id, 'txt')}" download="${filename}.txt">TXT 내려받기</a> · <a href="${libraryPath(item.id, 'json')}" download="${filename}.json">조문별 JSON 내려받기</a></p>`;
    results.textContent = '조문을 불러오는 중입니다.';
    try {
      if (!cache.has(item.id)) {
        cache.set(item.id, fetchJson(libraryPath(item.id, 'json')).catch(error => {
          cache.delete(item.id);
          throw error;
        }));
      }
      const record = await cache.get(item.id);
      if (current !== request) return;
      const entries = searchDocument(record, search.value);
      results.innerHTML = entries.length ? entries.map(entry => `
        <details><summary>${escapeHtml(entry.title)}</summary>
          ${entry.status ? `<p>${escapeHtml(entry.status)} ${entry.source_url ? sourceLink(entry.source_url) : ''}</p>` : ''}
          <div class="legal">${escapeHtml(entry.lines.join('\n\n'))}</div>
        </details>`).join('') : '<p>검색 결과가 없습니다.</p>';
    } catch {
      if (current === request) results.textContent = '지침 파일을 불러오지 못했습니다.';
    }
  }

  select.onchange = render;
  search.oninput = render;
  render();
}
