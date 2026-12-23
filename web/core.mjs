export function applicability(g, project) {
  if (!project.reference_date) return {status:'unknown', reasons:['적용 기준일 미입력']};
  if (!g.effective_from) return {status:'unknown', reasons:['지침 시행일 미확인']};
  if (project.reference_date < g.effective_from || (g.effective_to && project.reference_date > g.effective_to))
    return {status:'excluded', reasons:['적용 기간 밖']};
  const reasons = [];
  for (const key of ['ministry','agency','institution','program']) {
    const targets = g.scope?.[key] || [];
    if (!targets.length) continue;
    if (!project[key]) return {status:'unknown', reasons:[`${key} 정보 필요`]};
    if (!targets.includes(project[key].trim())) return {status:'excluded', reasons:[`${key} 불일치`]};
    reasons.push(`${project[key]} 일치`);
  }
  if (g.review_status !== 'verified') return {status:'unknown', reasons:['출처·적용 범위 검토 전', ...reasons]};
  return {status:'candidate', reasons:['시행일 조건 충족', ...reasons, '부칙·협약의 경과조치 별도 확인']};
}

export function pinGuideline(g, reason) {
  if (!reason.trim()) throw new Error('지정 사유를 입력하세요.');
  return {guideline_id:g.id, title:g.title, version:g.version, source_url:g.source_url,
    effective_from:g.effective_from, effective_to:g.effective_to || null,
    reason:reason.trim(), confirmed_at:new Date().toISOString()};
}
