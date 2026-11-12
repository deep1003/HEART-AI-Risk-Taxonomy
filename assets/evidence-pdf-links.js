/* Verified access alternatives only; bibliographic records remain unchanged. */
(function () {
  const replacements = Object.freeze({
    'https://arxiv.org/abs/2502.14143': 'https://arxiv.org/pdf/2502.14143',
    'https://arxiv.org/abs/2410.23472': 'https://arxiv.org/pdf/2410.23472',
    'https://doi.org/10.48550/arXiv.1511.03246': 'https://arxiv.org/pdf/1511.03246',
    'https://arxiv.org/abs/2407.01294': 'https://arxiv.org/pdf/2407.01294',
    'https://arxiv.org/abs/2406.13843': 'https://arxiv.org/pdf/2406.13843',
    'https://arxiv.org/abs/2503.05731': 'https://arxiv.org/pdf/2503.05731',
    'https://icml.cc/virtual/2025/51008': 'https://arxiv.org/pdf/2402.04247',
    'https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5030173': 'https://arxiv.org/pdf/2412.07780'
  });
  function preferEvidencePDF(card) {
    return {...card, Evidence_URL: replacements[card.Evidence_URL] || card.Evidence_URL,
      ...(Array.isArray(card.Evidence_References) ? {Evidence_References: card.Evidence_References.map(ref =>
        ({...ref, url: replacements[ref.url || ref.Evidence_URL] || ref.url || ref.Evidence_URL}))} : {})};
  }
  if (typeof module !== 'undefined') module.exports = {replacements, preferEvidencePDF};
  if (typeof window !== 'undefined') window.preferEvidencePDF = preferEvidencePDF;
})();

function renderEvidence(card) {
  const escape = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const refs = Array.isArray(card.Evidence_References) ? card.Evidence_References : [card];
  const unique = new Map();
  for (const ref of refs) {
    const url = ref.url || ref.Evidence_URL;
    if (!url) continue;
    const key = [url, ref.Evidence_Quote || ref.quote || ''].join('|');
    if (!unique.has(key)) unique.set(key, ref);
  }
  return [...unique.values()].map(ref => `<a class="evidence-link" href="${escape(ref.url || ref.Evidence_URL)}" target="_blank" rel="noopener noreferrer">${escape(ref.Evidence_Reference_Title || ref.title)}</a><p>${escape([ref.Evidence_Reference_Authors || ref.authors,ref.Evidence_Reference_Year || ref.year,ref.Evidence_Reference_Type || ref.type].filter(Boolean).join(' · '))}</p><blockquote>${escape(ref.Evidence_Quote || ref.quote)}</blockquote><p class="source-note">${escape(ref.Evidence_Quote_Location || ref.location)}</p>`).join('');
}
