import {applicability,pinGuideline} from './core.mjs';
import {setupLibrary} from './library.mjs';
const $ = s => document.querySelector(s);
const esc = value => String(value ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const link = url => /^https?:\/\//i.test(url || '') ? `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">원문 ↗</a>` : '원문 URL 확인 필요';
const empty = text => `<p class="notice">${esc(text)}</p>`;
const key = 'research-admin-agent.v1';
let db, law, publicGuidelines, publicComparisons, libraryGuidelines, selected = '';
let canSave = true;
function message(text){$('#message').textContent=text;}
function save(){if(!canSave) throw new Error('저장된 데이터 읽기 오류로 덮어쓰기를 중지했습니다.'); localStorage.setItem(key,JSON.stringify(db));}
const guidelines = () => [{id:law.metadata.id,title:law.metadata.title,version:`법률 제${law.metadata.promulgation_no}호`,issuer:'국가',effective_from:law.metadata.effective_from,source_url:law.metadata.source_url,scope:{},review_status:'verified',notes:'한국의 국가연구개발사업 관련 기본 법률. 적용 범위와 경과조치는 과제별로 확인합니다.'},...libraryGuidelines,...publicGuidelines,...db.guidelines];
const project = () => db.projects.find(p=>p.id===selected);
function renderLaw(){
  const q=$('#search').value.trim();
  const items=law.articles.filter(a=>(a.id+a.title+a.paragraphs.join('\n')).includes(q));
  $('#law-count').textContent=`${items.length}개 조문 / 총 ${law.articles.length}개 조문`;
  $('#articles').innerHTML=items.map(a=>`<article><h3>${esc(a.id)} · ${esc(a.title)}</h3><div class="legal">${esc(a.paragraphs.join('\n'))}</div></article>`).join('')||empty('검색 결과가 없습니다.');
}
function render(){
  const options=db.projects.map(p=>`<option value="${esc(p.id)}">${esc(p.name)} · ${esc(p.reference_date)}</option>`).join('');
  $('#project-list').innerHTML='<option value="">새 과제</option>'+options; $('#project-list').value=selected;
  const previous=$('#comparison-project').value;
  $('#comparison-project').innerHTML='<option value="">모든 지침</option>'+options; $('#comparison-project').value=previous;
  const p=project();
  for(const name of ['name','reference_date','ministry','agency','institution','program']) $('#project-form').elements[name].value=p?.[name]||'';
  $('#recommendations').innerHTML=p ? guidelines().map(g=>{
    const a=applicability(g,p); const assigned=p.assignments.some(x=>x.guideline_id===g.id);
    return `<div class="card"><span class="tag">${{candidate:'추천 후보',unknown:'정보·검토 필요',excluded:'추천 제외'}[a.status]}</span><strong>${esc(g.title)} · ${esc(g.version)}</strong><p class="muted">${esc(a.reasons.join(' · '))}</p><p>${esc(g.notes)} ${link(g.source_url)}</p>${assigned?'<span class="tag">지정됨</span>':`<label>지정 사유<input data-reason="${esc(g.id)}" placeholder="협약 제○조 적용 판본 확인 등"></label><button data-assign="${esc(g.id)}">이 판본 지정</button>`}</div>`;
  }).join(''):empty('과제를 저장하면 추천 후보와 수동 지정 기능을 사용할 수 있습니다.');
  $('#assigned').innerHTML=p?.assignments.length ? p.assignments.map(a=>`<div class="card"><strong>${esc(a.title)} · ${esc(a.version)}</strong><p>${esc(a.reason)}</p><p class="muted">시행일 ${esc(a.effective_from)} · 지정 ${esc(a.confirmed_at)} · ${link(a.source_url)}</p><button class="secondary" data-unassign="${esc(a.guideline_id)}">지정 해제</button></div>`).join(''):empty('아직 지정한 지침이 없습니다.');
  $('#comparison-guideline').innerHTML=guidelines().filter(g=>g.id!==law.metadata.id).map(g=>`<option value="${esc(g.id)}">${esc(g.issuer)} · ${esc(g.title)} · ${esc(g.version)}</option>`).join('');
  $('#catalog-list').innerHTML=guidelines().map(g=>`<div class="card"><strong>${esc(g.title)} · ${esc(g.version)}</strong><p>${esc(g.issuer)} · ${esc(g.effective_from)} ~ ${esc(g.effective_to||'종료일 미확인')} · ${g.review_status==='verified'?'출처·범위 대조 완료':'검토 전'} · ${link(g.source_url)}</p></div>`).join('');
  renderComparisons();
}
function renderComparisons(){
  const p=db.projects.find(p=>p.id===$('#comparison-project').value);
  const rows=[...publicComparisons,...db.comparisons].filter(c=>!p||p.assignments.some(a=>a.guideline_id===c.guideline_id));
  $('#comparison-table').innerHTML=rows.length?`<div class="table-scroll"><table><thead><tr><th>혁신법 기준</th><th>기관 지침 · 판본</th><th>차이 · 적용 조건</th><th>근거 · 검토</th></tr></thead><tbody>${rows.map(c=>{
    const a=law.articles.find(a=>a.id===c.article_id),g=guidelines().find(g=>g.id===c.guideline_id);
    return `<tr><td><strong>${esc(a?.id)} ${esc(a?.title)}</strong><details><summary>법률 원문</summary>${esc(a?.paragraphs.join('\n'))}</details></td><td>${esc(g?.issuer)} · ${esc(g?.version)}<br>${esc(c.locator)}<br>${esc(c.quote)}<br>${link(g?.source_url)}</td><td><span class="tag">${esc(c.kind)}</span><br>${esc(c.difference)}</td><td>${esc(c.authority)}<br><strong>${esc(c.review_status==='verified'?'검토 완료':'검토 전 · 예외 확정 아님')}</strong></td></tr>`;
  }).join('')}</tbody></table></div>`:empty('등록된 비교 기록이 없습니다. 기관 지침 원문과 조문 위치를 확인한 뒤 비교 기록을 추가하세요.');
}
function run(action){try{action();}catch(e){message(`처리하지 못했습니다: ${e.message}`);}}
async function main(){
  const fetchJson=async url=>{const r=await fetch(url); if(!r.ok)throw new Error(`${url} 로드 실패`); return r.json();};
  const libraryPromise = fetchJson('data/guideline-library.json');
  let library;
  [law,publicGuidelines,publicComparisons,library]=await Promise.all([
    ...['data/law.json','data/guidelines.json','data/comparisons.json'].map(fetchJson), libraryPromise,
  ]);
  libraryGuidelines = library.documents.filter(doc => !publicGuidelines.some(g => g.id === doc.id)).map(doc => ({
    ...doc,
    scope: {
      ministry: doc.ministry ? [doc.ministry] : [],
      institution: doc.group === '수행기관 기준' ? [doc.issuer] : [],
    },
  }));
  setupLibrary(library, fetchJson, esc, link);
  const ministryOptions = document.createElement('datalist');
  ministryOptions.id = 'project-ministries';
  for (const name of library.ministries.ministries) ministryOptions.append(new Option(name));
  $('#project-form').append(ministryOptions);
  $('#project-form').elements.ministry.setAttribute('list', ministryOptions.id);
  db={projects:[],guidelines:[],comparisons:[]};
  try{const stored=localStorage.getItem(key); if(stored){const parsed=JSON.parse(stored); if(!['projects','guidelines','comparisons'].every(k=>Array.isArray(parsed[k])))throw new Error('저장 형식 오류'); db=parsed;}}
  catch(e){canSave=false; message('기존 저장 데이터를 읽지 못했습니다. 덮어쓰기를 중지했습니다. 브라우저 저장소를 확인하세요.');}
  $('#version').textContent=`시행 ${law.metadata.effective_from} · 법률 제${law.metadata.promulgation_no}호 · 원문 확인 ${law.metadata.checked_on}`;
  $('#supplements').textContent=law.supplements.join('\n\n'); $('#supplements').classList.add('legal');
  $('#comparison-article').innerHTML=law.articles.map(a=>`<option value="${esc(a.id)}">${esc(a.id)} ${esc(a.title)}</option>`).join('');
  for(const b of document.querySelectorAll('[data-tab]'))b.onclick=()=>{for(const s of document.querySelectorAll('main>section'))s.hidden=s.id!==b.dataset.tab; for(const x of document.querySelectorAll('[data-tab]'))x.classList.toggle('active',x===b);};
  $('#search').oninput=renderLaw;
  $('#project-list').onchange=e=>{selected=e.target.value;render();};
  $('#comparison-project').onchange=renderComparisons;
  $('#project-form').onsubmit=e=>{e.preventDefault();run(()=>{
    const fields=Object.fromEntries(new FormData(e.target));
    if(!fields.name.trim())throw new Error('과제명을 입력하세요.');
    const p=project(); if(p){if(p.assignments.length&&['reference_date','ministry','agency','institution','program'].some(k=>p[k]!==fields[k]))throw new Error('적용 조건을 변경하려면 기존 지침 지정을 해제하고 다시 검토하세요.'); Object.assign(p,fields);}else{selected=crypto.randomUUID();db.projects.push({id:selected,...fields,assignments:[]});}
    save();render();message('과제를 저장했습니다.');
  });};
  $('#guideline-form').onsubmit=e=>{e.preventDefault();run(()=>{
    const f=Object.fromEntries(new FormData(e.target));
    if(!/^https?:\/\//i.test(f.source_url))throw new Error('HTTP 또는 HTTPS 원문 URL을 입력하세요.');
    if(f.effective_to&&f.effective_to<f.effective_from)throw new Error('종료일은 시행일 이후여야 합니다.');
    const scope={};for(const k of ['ministry','agency','institution','program']){scope[k]=f[k].trim()?[f[k].trim()]:[];delete f[k];}
    db.guidelines.push({...f,id:crypto.randomUUID(),scope,review_status:f.verified?'verified':'draft'});save();e.target.reset();render();message('지침 판본을 등록했습니다.');
  });};
  $('#comparison-form').onsubmit=e=>{e.preventDefault();run(()=>{
    const f=Object.fromEntries(new FormData(e.target));if(!guidelines().some(g=>g.id===f.guideline_id))throw new Error('기관 지침을 먼저 등록하세요.');
    db.comparisons.push({...f,id:crypto.randomUUID(),baseline_id:law.metadata.id,review_status:'draft',created_at:new Date().toISOString()}); save();e.target.reset();render();message('비교 기록을 검토 전 상태로 저장했습니다.');
  });};
  $('#recommendations').onclick=e=>run(()=>{const id=e.target.dataset.assign;if(!id)return;const g=guidelines().find(g=>g.id===id);const input=[...document.querySelectorAll('[data-reason]')].find(x=>x.dataset.reason===id);project().assignments.push({...pinGuideline(g,input.value),assessment_at_confirmation:applicability(g,project())});save();render();message('지침 판본과 지정 사유를 저장했습니다.');});
  $('#assigned').onclick=e=>run(()=>{const id=e.target.dataset.unassign;if(!id)return;project().assignments=project().assignments.filter(a=>a.guideline_id!==id);save();render();message('지정을 해제했습니다.');});
  $('#export').onclick=()=>{const url=URL.createObjectURL(new Blob([JSON.stringify({format:'research-admin-agent.v1',exported_at:new Date().toISOString(),...db},null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='research-admin-private-backup.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
  renderLaw();render();
}
main().catch(e=>message(`초기화 실패: ${e.message}. python tools/serve.py로 실행했는지 확인하세요.`));
