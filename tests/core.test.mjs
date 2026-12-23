import test from 'node:test';
import assert from 'node:assert/strict';
import {applicability,pinGuideline} from '../web/core.mjs';
const g={id:'v1',title:'fixture',version:'1',effective_from:'2026-01-01',effective_to:'2026-12-31',scope:{agency:['기관A']},review_status:'verified'};
test('추천에는 범위, 시행일, 검토 상태가 모두 필요하다',()=>{
  assert.equal(applicability(g,{reference_date:'2026-12-31',agency:'기관A'}).status,'candidate');
  assert.equal(applicability(g,{reference_date:'2027-01-01',agency:'기관A'}).status,'excluded');
  assert.equal(applicability(g,{reference_date:'2026-12-31',agency:'기관B'}).status,'excluded');
  assert.equal(applicability(g,{reference_date:'2026-12-31'}).status,'unknown');
  assert.equal(applicability({...g,review_status:'draft'},{reference_date:'2026-12-31',agency:'기관A'}).status,'unknown');
  assert.equal(applicability(g,{}).status,'unknown');
});
test('지정은 사유와 판본을 보존한다',()=>{
  assert.throws(()=>pinGuideline(g,' '));
  const pin=pinGuideline(g,'협약에서 지정');
  g.version='2';
  assert.equal(pin.version,'1');
  assert.equal(pin.reason,'협약에서 지정');
});
