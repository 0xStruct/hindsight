'use strict'
const $ = (id) => document.getElementById(id)
const esc = (s) =>
  String(s).replace(
    /[&<>"']/g,
    (ch) =>
      ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[
        ch
      ],
  )
const icons = {
  compare: 'M3 5h7v14H3z M14 5h7v14h-7z',
  spark: 'M10 3q0 9 8 9-8 0-8 9 0-9-8-9 8 0 8-9Z M19 2v6m-3-3h6',
  edit: 'M5 15 16 4a2 2 0 0 1 4 4L9 19l-6 2z M14 6l4 4',
  tree: 'M12 2 5 12h3l-5 6h18l-5-6h3Z M12 18v4',
  drop: 'M12 2C9 7 5 11 5 15a7 7 0 1 0 14 0c0-4-4-8-7-13Z',
  arrow: 'M4 12h16m-6-6 6 6-6 6',
  check: 'm4 12 5 5L20 6',
  pause: 'M8 5v14m8-14v14',
  fall: 'm4 5 14 14m0-11v11H7',
  info: 'M12 11v5m0-9v.5 M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0',
  close: 'm6 6 12 12M6 18 18 6',
  book: 'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
  replay: 'M3 10a9 9 0 1 1 1 7 M3 4v6h6 M12 7v5l4 2',
}
function icon(key) {
  return `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${icons[key]}"/></svg>`
}
const methods = {
  full: 'Full context',
  hybrid: 'Hybrid RAG',
  expanded: 'Expanded RAG',
}
const highlights = {
  parks: {
    full: 'Would the community trust the monitors? Require evidence of sustainable funding before cutting grants.',
    hybrid:
      'Withhold bonuses when patrol coverage falls. Compare GPS records and reports on either side of the maturity threshold.',
    expanded:
      'Protect the complaints budget. Use a published formula based on need and performance to adjust grants at maturity.',
  },
  connections: {
    full: 'Pay only for connections above a baseline. Cap household fees after testing affordability and offer a recoverable advance.',
    hybrid:
      'Offer installments or subsidies. A household may still need a waiver to avoid debt or selling assets.',
    expanded:
      'Pay for verified upstream work in stages. Keep the three-month service check for the final payment.',
  },
}
const countries = {
  P035923: 'South Africa',
  P035917: 'Malawi',
  P083952: 'Nicaragua',
  P001217: 'Kenya',
  P058503: 'Brazil',
  P006868: 'Colombia',
  P004014: 'Indonesia',
  P166752: 'Madagascar',
  P154803: 'Malawi',
  P074633: 'Nepal',
  P120798: 'Nigeria',
  P104945: 'Mozambique',
  P009542: 'Bangladesh',
  P069491: 'Philippines',
  P131194: 'Djibouti',
  P132979: 'Kenya',
  P106445: 'Panama',
  P162067: 'Nepal',
  P109961: 'Azerbaijan',
  P159378: 'Afghanistan',
  P003402: 'China',
  P006108: 'Bolivia',
  P037580: 'Benin',
  P165062: 'Niger',
  P103999: 'Bangladesh',
  P001667: 'Malawi',
  P125120: 'Mozambique',
  P113202: 'Benin',
}
const format = (x) => Number(x).toLocaleString('en-US')
const replayParams = new URLSearchParams(location.search)
const initialCase = replayParams.get('case')
const caseButtons = document.querySelectorAll('[data-case]')
let key = initialCase === 'connections' ? 'connections' : 'parks',
  method = 'full',
  vote = '',
  section = replayParams.get('view') || 'decision',
  live = null,
  pending = false,
  draftText = ''
const current = () => live || reviews[key][method]
const question = () =>
  draftText || (live ? live.proposal : reviews[key].proposal)
const hostedReplay = location.protocol === 'https:'
if (hostedReplay) {
  $('live').hidden = true
  $('edit').hidden = true
}
const smallMotion = matchMedia('(prefers-reduced-motion: reduce)')
function jump(el) {
  el.scrollIntoView({
    behavior: smallMotion.matches ? 'instant' : 'smooth',
    block: 'start',
  })
}
function chart() {
  const parks = key === 'parks'
  return `<div class="row"><h2>${parks ? 'Reported violations' : 'Payment schedule'}</h2>
 <span class="pill">${parks ? icon('fall') + '50%' : '3 months'}</span></div>
 ${
   parks
     ? `<svg role="img" aria-label="In this fictional example, reported violations fall from 40 in year one to 20 in year two." viewBox="0 0 440 170" class="plot">
 <defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="#60987a" stop-opacity=".32"/><stop offset="1" stop-color="#b6d4ac" stop-opacity=".09"/></linearGradient></defs>
 <g stroke="#d7dfd7" stroke-dasharray="4 4">${[32, 58, 84, 110].map((y) => `<path d="M32 ${y}H430"/>`).join('')}</g>
 <path d="M32 136H430" stroke="#c4cec6"/>
 <g fill="#67786e" font-size="12" text-anchor="end">${[40, 30, 20, 10, 0].map((v, i) => `<text x="22" y="${36 + i * 26}">${v}</text>`).join('')}</g>
 <path d="M62 32L398 84V136H62Z" fill="url(#fill)"/>
 <path d="M62 32L398 84" stroke="#1a634c" stroke-width="3" fill="none"/>
 <g fill="white" stroke="#1a634c" stroke-width="3"><circle cx="62" cy="32" r="5.5"/><circle cx="398" cy="84" r="5.5"/></g>
 <g fill="#194d3c" font-size="19" text-anchor="middle" font-weight="bold"><text x="62" y="17">40</text><text x="398" y="69">20</text></g>
 <g font-size="13" text-anchor="middle" fill="#4d6055"><text x="62" y="159">Year 1</text><text x="398" y="159">Year 2</text></g></svg>`
     : `<ol class="timeline"><li>Utility funds the work</li><li>Household connects</li><li>Three months of reliable service</li><li>Payment after verification</li></ol>`
 }
 <p class="fig">${icon('info')}${parks ? 'Illustrative data · Fictional reserve' : 'Illustrative timeline · Fictional utility'}</p>`
}
function renderCase() {
  const parks = key === 'parks'
  for (const button of caseButtons) {
    button.setAttribute('aria-pressed', String(button.dataset.case === key))
  }
  $('art').innerHTML = landscape(!parks)
  $('question').innerHTML = parks
    ? 'Would you pay<br>the <em>bonus?</em>'
    : 'When should<br>utilities <em>get paid?</em>'
  $('subtitle').textContent = parks
    ? 'In this example, reported violations fell from 40 to 20.'
    : 'In this example, a utility covers costs before it gets paid.'
  $('chart').innerHTML = chart()
  $('yes').innerHTML =
    icon('check') + (parks ? 'Pay the bonus' : 'Approve rule')
  $('no').innerHTML = icon('pause') + (parks ? 'Hold payment' : 'Revise rule')
  $('proposal').textContent = question()
  $('mode').textContent = draftText
    ? 'Local draft'
    : live
      ? 'Live result'
      : 'Offline replay'
  $('proposalHeading').textContent = draftText
    ? 'Your draft'
    : live
      ? 'Your proposal'
      : 'The proposal'
  $('reason').hidden = true
  updateVote()
  renderReview()
}
function updateVote() {
  for (const id of ['yes', 'no']) {
    if (vote) $(id).setAttribute('aria-pressed', String(id === vote))
    else $(id).removeAttribute('aria-pressed')
  }
  $('voteStatus').textContent = vote ? 'Vote recorded locally' : ''
}
function choose(v) {
  vote = v
  updateVote()
  const parks = key === 'parks'
  $('reason').hidden = false
  $('reason').innerHTML =
    `<div class="row"><h2>${parks ? 'Same chart, two explanations' : 'One rule, two bottlenecks'}</h2><button class="link" data-action="back">Change vote</button></div>
 <p class="voted">You chose “${$(v).textContent}”. ${parks ? 'Both fictional scenarios start with 40 incidents, all reported.' : 'The timing of a payment can change who gets connected.'}</p>
 <div class="split">${
   parks
     ? `<div><h3>Fewer incidents</h3><div class="formula">20 incidents × 100% reported = 20</div><p>Reporting stays complete. Illegal activity halves.</p></div>
 <div><h3>Less reporting</h3><div class="formula">40 incidents × 50% reported = 20</div><p>Illegal activity is unchanged. Half the cases go unrecorded.</p></div>`
     : `<div><h3>Utility cash flow</h3><p>Even if customers are ready, the utility may have too little cash to start construction.</p></div><div><h3>Household cost</h3><p>Even if mains are ready, a high connection fee can keep families from signing up.</p></div>`
 }</div>
 <p class="fine">Hypothetical example · ${live || draftText ? 'Based on the original case. ' : ''}No measured project outcomes.</p>`
  section = 'decision'
  renderReview()
  $('reason').focus({ preventScroll: true })
  jump($('reason'))
}
function modal(title, body, drawer = false) {
  $('dialogTitle').textContent = title
  $('dialog').className = drawer ? 'drawer' : ''
  $('content').innerHTML = body
  if (!$('dialog').open) $('dialog').showModal()
  $('dialog').scrollTop = 0
}
function edit() {
  modal(
    'Edit proposal',
    `<form id="editor">
 <label for="draft">Committee proposal</label>
 <textarea id="draft" rows="6" required maxlength="3000">${esc(question())}</textarea>
 <p class="fine">Saved reviews cover the original wording. To review an edit, send it with the screened archive to Savant 1.4. This is a billable request of about 2.44 million input tokens. Use public information only.</p>
 <div class="actions"><button type="button" class="border" data-action="reset">Reset</button>
 <button class="border" type="button" data-action="apply">Use draft</button><button class="solid" type="submit">${icon('spark')} Run live review</button></div>
 </form>`,
  )
  $('editor').onsubmit = (e) => {
    e.preventDefault()
    const text = $('draft').value.trim()
    if (text) runLive(text)
    else {
      $('draft').value = ''
      $('draft').reportValidity()
    }
  }
  $('draft').focus()
}
for (const [id, ic] of [
  ['compare', 'compare'],
  ['live', 'spark'],
  ['close', 'close'],
  ['edit', 'edit'],
  ['methodHelp', 'info'],
])
  $(id).insertAdjacentHTML('afterbegin', icon(ic))
$('yes').onclick = () => choose('yes')
$('no').onclick = () => choose('no')
for (const button of caseButtons) {
  button.insertAdjacentHTML('afterbegin', icon(button.dataset.case === 'parks' ? 'tree' : 'drop'))
  button.onclick = () => {
    if (button.dataset.case === key) return
    key = button.dataset.case
    if (location.protocol !== 'file:') {
      const url = new URL(location.href)
      url.searchParams.set('case', key)
      url.searchParams.delete('view')
      url.searchParams.delete('packet')
      if (url.hash === '#review') url.hash = ''
      history.replaceState(null, '', url)
    }
    reset()
  }
}
$('methodHelp').onclick = () => {
  modal('How reviews are made', `
    <ol class="method-steps">
      <li><strong>Savant reviews the rule.</strong> Savant reads the proposal and 7,748 World Bank evaluation lessons in one request, flags risks and drafts a revised rule.</li>
      <li><strong>We check the citations.</strong> We match claims to the original reports and flag errors. Compare the full-archive answer with two retrieval baselines, all graded blindly by Savant.</li>
      <li><strong>Snap checks readiness.</strong> Snap uses the revised rule and a case-specific checklist to decide whether to ask for more records or send the evidence for human review.</li>
    </ol>
    <p class="fine">This replay shows saved responses. Your vote stays in this browser.</p>
    <a class="sourceLink" href="https://github.com/0xStruct/hindsight/blob/main/entry/RESULTS.md" target="_blank" rel="noopener noreferrer">Read the evaluation and source audit ↗</a>
  `)
}
$('close').onclick = () => $('dialog').close()
$('dialog').onclick = (e) => {
  if (e.target === $('dialog') && !pending) {
    const r = $('dialog').getBoundingClientRect()
    if (
      e.clientX < r.left ||
      e.clientX > r.right ||
      e.clientY < r.top ||
      e.clientY > r.bottom
    )
      $('dialog').close()
  }
}
$('edit').onclick = edit
function reset() {
  live = null
  draftText = ''
  vote = ''
  section = 'decision'
  method = 'full'
  $('dialog').close()
  renderCase()
}
function stats(r) {
  return `<div class="meta"><span>${r.input_tokens == null ? 'Usage unavailable' : format(r.input_tokens) + ' in · ' + format(r.output_tokens) + ' out'}</span><span>${r.elapsed_seconds.toFixed(2)} s</span></div>`
}
function sources(r) {
  if (!r.evidence.length)
    return '<p>No passages were supplied for this response.</p>'
  return r.evidence
    .map((item) => {
      const mismatch = item.kind === 'Wrong review'
      const title = item.page
        ? countries[item.review_id.split('-')[0]] || 'World Bank evaluation'
        : mismatch
          ? 'Rejected attribution'
          : 'Unverified source'
      return `<details class="source" ${mismatch ? '' : 'open'}>
   <summary><strong>${esc(title)}</strong> <span class="id">${esc(item.review_id)}</span> <span class="pill ${item.page ? '' : 'warm'}">${esc(item.kind)}</span></summary>
   <blockquote>“${esc(item.fragment)}”</blockquote>
   <p>${esc(item.note)}</p>
   ${item.page ? `<a class="sourceLink" target="_blank" rel="noopener noreferrer" href="${esc(item.url)}">Original report · PDF p. ${esc(item.page)} ↗</a>` : mismatch ? `<a class="sourceLink" target="_blank" rel="noopener noreferrer" href="${esc(item.correction)}">Correct source · P075997-ICRR · PDF p. 9 ↗</a>` : ''}
   ${!mismatch ? `<p class="fine"><b>Model application</b> · ${esc(item.application)}</p>` : ''}
  </details>`
    })
    .join('')
}
function caution(review = current()) {
  if (review !== current()) return ''
  if (live)
    return '<p class="notice">Live output. The text check only looks for a matching fragment under the cited ID. These findings have not been checked against the original reports.</p>'
  if (key === 'parks' && method === 'full')
    return (
      '<p class="notice">Source correction · The Cape Peninsula attribution in this answer is wrong. The passage is from <a href="' +
      esc(current().evidence[0].correction) +
      '" target="_blank" rel="noopener noreferrer">C.A.P.E. · P075997-ICRR, p. 9 ↗</a>. The audit excludes that citation.</p>'
    )
  if (key === 'parks' && method === 'hybrid')
    return '<p class="notice">The <a href="https://documents1.worldbank.org/curated/en/306671474908737714/pdf/000020051-20140522103832.pdf#page=2" target="_blank" rel="noopener noreferrer">Slovak review · P008842-ICRR, p. 2 ↗</a> discusses barriers to revenue incentives. Its wording does not establish the model’s ranking of causes.</p>'
  return ''
}
function clause(r, original, prior = 'Original proposal') {
  return `<div class="split clause"><div><h3 class="kicker">${prior}</h3><p>${esc(original)}</p></div>
 <div><h3 class="kicker">Savant’s revision</h3><p>${esc(r.replacement_clause)}</p></div></div>
 <details class="challenge"><summary>What could still go wrong?</summary>
 <div class="kicker">Self-critique · Same response</div><p>${esc(r.challenge)}</p>
 ${caution(r)}<p class="fine"><b>Uncertainty</b> · ${esc(r.uncertainty)}</p></details>`
}
function decision(r) {
  return `<div class="decision">
 <div><h3 class="kicker">Main risk</h3><p class="lead">${esc(r.risk)}</p></div>
 <div><h3>Another explanation</h3><p>${esc(r.alternative)}</p></div>
 <div><h3>What to check</h3><p>${esc(r.test)}</p></div>
 </div>`
}
function renderReview() {
  if (draftText) {
    $('review').innerHTML =
      '<article class="card"><h2>Draft awaiting review</h2><p class="introText">This edit stays in your browser. The saved reviews cover the original proposal.</p><div class="actions"><button class="solid" data-action="review-draft">Review this draft</button><button class="border" data-action="restore">Original replay</button></div></article>'
    return
  }
  const r = current(),
    savedFull = !live && method === 'full',
    second = reviews[key].followup,
    follow = savedFull && Boolean(second)
  const pages = r.evidence.filter((x) => x.page).length
  const label = live ? 'Live review' : methods[method] + ' · Offline replay'
  const options = {
    decision: 'Assessment',
    sources: live
      ? 'Citations (' + r.evidence.length + ')'
      : 'Sources (' + pages + '/' + r.evidence.length + ')',
    clause: 'Revised clause',
  }
  if (follow) options.followup = 'Second review'
  if (savedFull && snapReplays[key]) options.snap = 'Snap evidence check'
  if (!Object.hasOwn(options, section)) section = 'decision'
  const tabs = Object.entries(options)
    .map(
      ([k, v]) =>
        `<button data-section="${k}" aria-pressed="${k === section}">${v}</button>`,
    )
    .join('')
  let content
  if (section === 'sources') {
    content = `<p class="fine">${live ? 'Unverified live citations.' : pages + ' of ' + r.evidence.length + ' passages located in the cited reports. Excerpts appear as Savant returned them. The notes summarize the source audit.'}</p>${caution()}${sources(r)}`
  } else if (section === 'clause') {
    content =
      clause(r, question()) +
      (follow
        ? '<button class="link next" data-section="followup">See the fresh review ' +
          icon('arrow') +
          '</button>'
        : '')
  } else if (section === 'snap') {
    content = snapPanel()
  } else if (section === 'followup') {
    const parks = key === 'parks'
    const title = parks ? 'Could conservation outlast the fund?' : 'What could still go wrong with utility payments?'
    const verdict = { approve: 'It recommended approval.', revise: 'It recommended another revision.', defer: 'It recommended deferring the decision.' }[second.decision]
    const example = parks
      ? ` <a href="${esc(second.evidence[1].url)}" target="_blank" rel="noopener noreferrer">Bolivia · P006108-PPAR, p. 23 ↗</a> describes how support from communities, NGOs and donors helped sustain results without a dedicated long-term fund.`
      : ' The review highlights a risk of delayed payment after a recoverable advance has already been spent.'
    const note = parks
      ? ''
      : '<p class="notice">Review notes · The new clause leaves the three-month service requirement and household fee cap underspecified. The <a href="https://documents1.worldbank.org/curated/en/660481474503130943/pdf/000020051-20140529070137.pdf#page=2" target="_blank" rel="noopener noreferrer">Indonesia review · P003990-ICRR, p. 2 ↗</a> says communities saw benefits from water supply. It does not show that connection fees were affordable.</p>'
    content = `<h3>${title}</h3>
   <p class="fine">Fresh Savant 1.4 session · Offline replay · Full archive · Unscored</p>${stats(second)}
   <p class="introText">We gave Savant the proposed revision and asked what could still go wrong. ${verdict}${example}</p>
   ${decision(second)}${clause(second, r.replacement_clause, 'First revision')}${note}
   <details class="challenge"><summary>Inspect the cited passages</summary>${sources(second)}</details>`
  } else {
    content =
      decision(r) +
      `<div class="actions"><button class="border" data-section="sources">${icon('book')} Inspect sources</button><button class="solid" data-section="clause">Read revision ${icon('arrow')}</button></div>`
  }
  $('review').innerHTML = `<div class="reviewHead row">
   <div><h2>Savant’s review</h2><p class="fine">Savant 1.4 · ${label}</p></div>
   <div class="tools">${live || method !== 'full' ? '<button class="link" data-action="restore">' + icon('replay') + 'Original replay</button>' : ''}<button class="link" data-action="compare">${icon('compare')}Compare reviews</button></div>
   </div>
   <article class="card reviewCard">
   <div class="row auditHead"><div class="tags"><span class="pill warm">${esc(r.decision[0].toUpperCase() + r.decision.slice(1))}</span><span>${live ? 'Custom proposal' : methods[method]}</span></div>
   ${stats(r)}</div>
   <nav aria-label="Review sections">${tabs}</nav>
   <div class="reading">${content}</div>
   </article>`
}
const snapActions = {
  request_evidence: 'Request independent records',
  review_conflict: 'Investigate conflicting evidence',
  committee_review: 'Send to the committee for review',
}
const snapSelections = { [key]: replayParams.get('packet') }

function snapOutput(result, mode) {
  return `<div class="snap-result">
    <p class="kicker">${mode} · Snap 1.3</p>
    <h3>${esc(snapActions[result.choice])}</h3>
    <p class="fine">${esc(result.elapsed_seconds.toFixed(2))} s · Human decision required</p>
  </div>`
}

function snapPanel() {
  const { checks, cases } = snapReplays[key]
  const snapCase = Object.hasOwn(cases, snapSelections[key]) ? snapSelections[key] : Object.keys(cases)[0]
  const options = Object.entries(cases).map(([id, example]) =>
    `<option value="${id}" ${id === snapCase ? 'selected' : ''}>${esc(example.title)}</option>`
  ).join('')
  const sample = cases[snapCase]
  return `<div class="snap-grid">
    <div>
      <h3>Is the evidence ready for a vote?</h3>
      <p>Snap receives Savant’s revised clause, the checklist, and the committee’s observations.</p>
      <ul>${checks.map(check => `<li>${esc(check)}</li>`).join('')}</ul>
    </div>
    <div>
      <label for="snapCase">Fictional evidence packet</label>
      <select id="snapCase">${options}</select>
      <label for="snapText">Observations</label>
      <textarea id="snapText" maxlength="3000" rows="6" ${hostedReplay ? 'readonly' : ''}>${esc(sample.observations)}</textarea>
      <div id="snapOutput" aria-live="polite">${snapOutput(sample, 'Offline replay')}</div>
      ${hostedReplay ? '' : '<button id="snapLive" class="border" type="button">Check with Snap live</button>'}
    </div>
  </div>`
}

async function checkWithSnap(button) {
  const output = $('snapOutput')
  const observations = $('snapText').value.trim()
  if (!observations) {
    output.textContent = 'Enter the observations to check.'
    return
  }
  if (location.protocol !== 'http:' || location.hostname !== '127.0.0.1') {
    output.textContent = 'For a live check, open the address from python3 entry/server.py --live.'
    return
  }
  button.disabled = true
  output.textContent = 'Snap is checking the evidence…'
  try {
    const response = await fetch('/api/snap', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ case: key, observations }),
      signal: AbortSignal.timeout(45000),
    })
    const result = await response.json()
    if (!response.ok) throw new Error(result.error)
    if (
      result.model !== 'subq-snap-1.3' ||
      !Object.hasOwn(snapActions, result.choice) ||
      !Number.isFinite(result.elapsed_seconds)
    ) throw new Error('Snap returned an invalid decision.')
    if (output.isConnected && $('snapText').value.trim() === observations)
      output.innerHTML = snapOutput(result, 'Live check')
  } catch (error) {
    if (output.isConnected && $('snapText').value.trim() === observations)
      output.textContent = error.name === 'TimeoutError' ? 'Snap timed out. Try again.' : error.message
  } finally {
    button.disabled = false
  }
}

document.addEventListener('change', (event) => {
  if (event.target.id !== 'snapCase') return
  snapSelections[key] = event.target.value
  const example = snapReplays[key].cases[snapSelections[key]]
  $('snapText').value = example.observations
  $('snapOutput').innerHTML = snapOutput(example, 'Offline replay')
})

document.addEventListener('input', (event) => {
  if (event.target.id === 'snapText') $('snapOutput').textContent = 'Edited observations. Run a live check to evaluate this packet.'
})

document.addEventListener('click', (event) => {
  if (event.target.closest('#snapLive')) checkWithSnap($('snapLive'))
})

function compare() {
  modal(
    'Compare reviews',
    `<p class="fine">${key === 'parks' ? 'Protected areas' : 'Utility connections'} · Original proposal · Offline replay</p>
 <p class="introText">All three Savant 1.4 reviews recommended revision.</p>
 ${Object.keys(methods)
   .map((k) => {
     const r = reviews[key][k]
     return `<article class="comparison">
    <div class="row"><h3>${methods[k]}</h3><span class="pill">${r.score}/10</span></div>
    <p>${esc(highlights[key][k])}</p>
    ${stats(r)}
    <p class="fine">${r.evidence.filter((x) => x.page).length}/4 cited PDF matches${r.cached_input_tokens ? ' · ' + format(r.cached_input_tokens) + ' cached input tokens' : ''}</p>
    <button class="link" data-method="${k}">Open saved review ${icon('arrow')}</button>
   </article>`
   })
   .join('')}
 <h3>How to read these scores</h3>
 <p class="fine">Token counts include instructions. Times cover successful requests. Hybrid RAG searched with the proposal. Expanded RAG added four hand-written searches informed by known examples.</p>
 <p class="fine">A fresh session of the same model graded anonymous answers once per case. It scored risk, test, evidence, clause and self-critique from 0–2 each. Full context scored 9/10 on both proposals. The best retrieval review scored 10/10 on each.</p>
 <p class="fine">${key === 'parks' ? 'Full context lost a point for a wrong project ID. Hybrid lost a point for its funding transition. The follow-up reviewed a different clause and is excluded.' : 'The grader deducted a point from full context for an extraction discrepancy. The Djibouti PDF supports the quotation. We kept the original score.'}</p>`,
    true,
  )
}
$('compare').onclick = compare
document.addEventListener('click', (e) => {
  const button = e.target.closest('button')
  if (!button) return
  const { action, section: target, method: pick } = button.dataset
  if (action === 'compare') compare()
  if (action === 'reset') {
    $('draft').value = reviews[key].proposal
    $('draft').focus()
  }
  if (action === 'apply') {
    const text = $('draft').value.trim()
    if (!text) {
      $('draft').value = ''
      $('draft').reportValidity()
      return
    }
    draftText = text === reviews[key].proposal ? '' : text
    live = null
    vote = ''
    method = 'full'
    section = 'decision'
    $('dialog').close()
    renderCase()
    jump($('proposalHeading'))
  }
  if (action === 'review-draft') edit()
  if (action === 'restore') {
    reset()
    jump($('review'))
  }
  if (action === 'back') {
    jump($('proposalHeading'))
    $(vote).focus({ preventScroll: true })
  }
  if (target) {
    section = target
    renderReview()
    const tab = document.querySelector('nav [aria-pressed=true]')
    tab.focus({ preventScroll: true })
    jump($('review'))
  }
  if (pick) {
    if (live || draftText) reset()
    method = pick
    section = 'decision'
    $('dialog').close()
    renderReview()
    $('review').focus({ preventScroll: true })
    jump($('review'))
  }
})
renderCase()
if (location.hash === '#review') $('review').scrollIntoView({ behavior: 'instant' })

$('live').onclick = edit
$('dialog').addEventListener('cancel', (e) => {
  if (pending) e.preventDefault()
})
async function runLive(text) {
  if (pending) return
  const local =
    location.protocol === 'http:' && location.hostname === '127.0.0.1'
  const form = $('editor')
  if (!local) {
    if (!$('localOnly'))
      form.insertAdjacentHTML(
        'beforeend',
        '<p class="notice" id="localOnly" role="alert">This copy runs offline. For live reviews, run <code>python3 entry/server.py --live</code> from a configured checkout and open the printed address. Your draft stays here.</p>',
      )
    return
  }
  pending = true
  $('close').disabled = true
  const started = Date.now()
  const controller = new AbortController()
  const timeout = setTimeout(() => controller.abort(), 17 * 60 * 1000)
  modal(
    'Reviewing your proposal',
    `<p role="status" class="loading">Savant 1.4 is reading the full archive.</p>
 <p class="fine">About 2.44 million input tokens. The recorded full reviews took several minutes. Keep this window open.</p><p id="elapsed">0 s elapsed</p><button class="border" id="stopWaiting">Stop waiting</button><p class="fine">Leaving this view does not cancel a request already sent to Savant.</p>`,
  )
  $('stopWaiting').onclick = () => controller.abort()
  const elapsed = setInterval(
    () =>
      ($('elapsed').textContent =
        Math.floor((Date.now() - started) / 1000) + ' s elapsed'),
    1000,
  )
  try {
    const res = await fetch('/api/review', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ case: key, proposal: text }),
      signal: controller.signal,
    })
    const result = await res.json()
    if (!res.ok)
      throw new Error(result.error || 'The server could not return a review.')
    if (
      !result ||
      result.proposal !== text ||
      !['approve', 'revise', 'defer'].includes(result.decision) ||
      !Array.isArray(result.evidence) ||
      result.evidence.length > 4 ||
      !result.evidence.every((item) =>
        item && ['review_id', 'fragment', 'application', 'kind', 'note'].every(
          (field) => typeof item[field] === 'string' && item[field].trim(),
        ) && ['Archive match', 'Unconfirmed'].includes(item.kind) &&
        !item.page && !item.correction,
      ) ||
      !Number.isFinite(result.elapsed_seconds) ||
      ![
        'risk',
        'alternative',
        'test',
        'replacement_clause',
        'challenge',
        'uncertainty',
      ].every((k) => typeof result[k] === 'string' && result[k].trim())
    )
      throw new Error(
        'The review was incomplete. No live result was displayed.',
      )
    live = result
    draftText = ''
    vote = ''
    section = 'decision'
    method = 'full'
    $('dialog').close()
    renderCase()
    jump($('review'))
  } catch (err) {
    const message =
      err.name === 'AbortError'
        ? 'Stopped waiting. A request may still be running on the server.'
        : err instanceof SyntaxError
          ? 'Invalid response. Check the local server.'
          : err.message
    modal(
      'Live review unavailable',
      `<p role="alert">${esc(message)}</p>
    <p class="fine">Your previous view is unchanged. Retrying sends another potentially billable request.</p>
    <div class="actions"><button id="offline" class="border">Original replay</button><button id="reviseDraft" class="border">Edit draft</button><button class="solid" id="again">Retry</button></div>`,
    )
    $('again').onclick = () => runLive(text)
    $('offline').onclick = () => {
      reset()
      jump($('review'))
    }
    $('reviseDraft').onclick = () => {
      edit()
      $('draft').value = text
    }
  } finally {
    clearInterval(elapsed)
    clearTimeout(timeout)
    pending = false
    $('close').disabled = false
  }
}
