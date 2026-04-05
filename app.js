document.addEventListener('DOMContentLoaded', function () {

  // ── Landing page ───────────────────────────────────────────────
  var landing  = document.getElementById('landing');
  var appWrap  = document.getElementById('app-wrap');
  var startBtn = document.getElementById('start-btn');
  var backBtn  = document.getElementById('back-btn');

  // Particle canvas
  var canvas = document.getElementById('particles');
  var ctx    = canvas.getContext('2d');
  var pts    = [];

  function resizeCanvas() {
    canvas.width  = landing.offsetWidth;
    canvas.height = landing.offsetHeight;
  }
  resizeCanvas();
  window.addEventListener('resize', resizeCanvas);

  for (var i = 0; i < 70; i++) {
    pts.push({
      x:  Math.random() * canvas.width,
      y:  Math.random() * canvas.height,
      vx: (Math.random() - .5) * .4,
      vy: (Math.random() - .5) * .4,
      r:  Math.random() * 1.8 + .5,
      a:  Math.random() * .5 + .1
    });
  }

  function drawParticles() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    pts.forEach(function (p) {
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0) p.x = canvas.width;
      if (p.x > canvas.width)  p.x = 0;
      if (p.y < 0) p.y = canvas.height;
      if (p.y > canvas.height) p.y = 0;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(108,99,255,' + p.a + ')';
      ctx.fill();
    });
    // Draw connecting lines
    for (var i = 0; i < pts.length; i++) {
      for (var j = i + 1; j < pts.length; j++) {
        var dx = pts[i].x - pts[j].x;
        var dy = pts[i].y - pts[j].y;
        var dist = Math.sqrt(dx*dx + dy*dy);
        if (dist < 120) {
          ctx.beginPath();
          ctx.moveTo(pts[i].x, pts[i].y);
          ctx.lineTo(pts[j].x, pts[j].y);
          ctx.strokeStyle = 'rgba(108,99,255,' + (.12 * (1 - dist/120)) + ')';
          ctx.lineWidth = .6;
          ctx.stroke();
        }
      }
    }
    requestAnimationFrame(drawParticles);
  }
  drawParticles();

  // Start button
  startBtn.addEventListener('click', function () {
    landing.style.transition = 'opacity .35s ease, transform .35s ease';
    landing.style.opacity    = '0';
    landing.style.transform  = 'translateY(-20px)';
    setTimeout(function () {
      landing.classList.add('hidden');
      appWrap.classList.remove('hidden');
      window.scrollTo({ top: 0 });
    }, 350);
  });

  // Back button
  backBtn.addEventListener('click', function () {
    appWrap.classList.add('hidden');
    landing.classList.remove('hidden');
    landing.style.opacity   = '1';
    landing.style.transform = 'translateY(0)';
    window.scrollTo({ top: 0 });
  });

  var API = 'http://localhost:8000';
  var candCount = 0;

  // ── Helpers ───────────────────────────────────────────────────────
  function esc(s) {
    return String(s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function get(id) { return document.getElementById(id); }

  function parseList(str) {
    return str.split(',').map(function (s) { return s.trim().toLowerCase(); }).filter(Boolean);
  }

  // ── Server ping ───────────────────────────────────────────────────
  function ping() {
    fetch(API + '/info')
      .then(function (r) {
        get('server-dot').className    = r.ok ? 'server-dot online' : 'server-dot offline';
        get('server-label').textContent = r.ok ? 'Server Online'    : 'Server Offline';
      })
      .catch(function () {
        get('server-dot').className    = 'server-dot offline';
        get('server-label').textContent = 'Server Offline';
      });
  }
  ping();
  setInterval(ping, 5000);

  // ── PDF / TXT extraction ──────────────────────────────────────────
  function extractText(file) {
    return new Promise(function (resolve, reject) {
      if (file.name.toLowerCase().endsWith('.txt')) {
        var reader = new FileReader();
        reader.onload  = function (e) { resolve(e.target.result); };
        reader.onerror = reject;
        reader.readAsText(file);
      } else {
        file.arrayBuffer().then(function (buf) {
          pdfjsLib.getDocument({ data: buf }).promise.then(function (pdf) {
            var pages = [];
            for (var p = 1; p <= pdf.numPages; p++) { pages.push(p); }
            var texts = [];
            var done  = 0;
            pages.forEach(function (p) {
              pdf.getPage(p).then(function (page) {
                page.getTextContent().then(function (content) {
                  texts[p - 1] = content.items.map(function (i) { return i.str; }).join(' ');
                  done++;
                  if (done === pages.length) resolve(texts.join('\n'));
                });
              });
            });
            if (pages.length === 0) resolve('');
          }).catch(reject);
        }).catch(reject);
      }
    });
  }

  // ── Resume parser ─────────────────────────────────────────────────
  var SKILLS_DB = [
    'python','java','javascript','typescript','c++','c#','go','rust','ruby','php',
    'swift','kotlin','scala','matlab','react','vue','angular','svelte','nextjs',
    'html','css','sass','tailwind','bootstrap','webpack','vite','node.js','nodejs',
    'express','django','flask','fastapi','spring','laravel','rails','graphql','rest',
    'sql','mysql','postgresql','mongodb','redis','elasticsearch','sqlite','oracle',
    'pandas','numpy','tensorflow','pytorch','scikit-learn','keras',
    'machine learning','deep learning','nlp','data science','data analysis',
    'power bi','tableau','excel','spark','hadoop','kafka','airflow',
    'aws','azure','gcp','docker','kubernetes','terraform','ci/cd','jenkins',
    'github actions','linux','bash','git','react native','flutter','android','ios',
    'agile','scrum','jira','figma','communication','leadership','problem solving'
  ];

  function parseResume(text, filename) {
    var lower = text.toLowerCase();

    // Name
    var nameM = text.match(/^([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})/m)
             || text.match(/name[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})/i);
    var name  = nameM ? nameM[1].trim()
                      : filename.replace(/\.(pdf|txt)$/i, '').replace(/[_\-]/g, ' ');

    // Email
    var emailM = text.match(/[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}/);
    var email  = emailM ? emailM[0] : '';

    // Experience - explicit mentions first, then date ranges
    var exp = 0;
    var ep1 = text.match(/(\d+)\+?\s*years?\s+of\s+(?:professional\s+|relevant\s+|work\s+)?experience/i);
    var ep2 = text.match(/experience\s*[:\s]\s*(\d+)\+?\s*years?/i);
    var ep3 = text.match(/(\d+)\+?\s*yrs?\.?\s+(?:of\s+)?(?:exp|experience)/i);
    var ep4 = text.match(/over\s+(\d+)\s+years?/i);
    var ep5 = text.match(/(\d+)\+\s*years?/i);
    if (ep1)      exp = parseInt(ep1[1]);
    else if (ep2) exp = parseInt(ep2[1]);
    else if (ep3) exp = parseInt(ep3[1]);
    else if (ep4) exp = parseInt(ep4[1]);
    else if (ep5) exp = parseInt(ep5[1]);

    if (!exp) {
      var normT = text.replace(/[\u2013\u2014\u2012\u2015]/g, '-');
      var simpleRe = /(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?((?:19|20)\d{2})\s*(?:-|to)\s*(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?((?:19|20)\d{2}|present|current|now)/gi;
      var dm;
      var nowY = new Date().getFullYear();
      var segs = [];
      while ((dm = simpleRe.exec(normT)) !== null) {
        var sy = parseInt(dm[1]);
        var eyStr = dm[2].toLowerCase();
        var ey = /present|current|now/.test(eyStr) ? nowY : parseInt(dm[2]);
        if (!isNaN(sy) && !isNaN(ey) && ey >= sy && sy >= 1970 && sy <= nowY) {
          segs.push([sy, ey]);
        }
      }
      if (segs.length) {
        segs.sort(function(a,b){ return a[0]-b[0]; });
        var merged = [segs[0].slice()];
        for (var si = 1; si < segs.length; si++) {
          var last = merged[merged.length-1];
          if (segs[si][0] <= last[1]) { last[1] = Math.max(last[1], segs[si][1]); }
          else { merged.push(segs[si].slice()); }
        }
        var tot = 0;
        for (var mi = 0; mi < merged.length; mi++) { tot += merged[mi][1] - merged[mi][0]; }
        exp = Math.min(tot, 45);
      }
    }

    // Skills
    var skills = SKILLS_DB.filter(function (sk) {
      var escaped = sk.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      return new RegExp('\\b' + escaped + '\\b', 'i').test(lower);
    });

    // Education
    var edu = '';
    if (/\bph\.?d\b/i.test(lower))                                          edu = 'PhD';
    else if (/\b(master|m\.sc|m\.tech|mba)\b/i.test(lower))                edu = 'Masters';
    else if (/\b(bachelor|b\.sc|b\.tech|undergraduate)\b/i.test(lower))    edu = 'Bachelors';
    else if (/\b(diploma|associate)\b/i.test(lower))                        edu = 'Diploma';
    else if (/\b(university|college|institute|degree)\b/i.test(lower))     edu = 'Bachelors';

    var notes = text.replace(/\s+/g, ' ').trim().slice(0, 300);
    return { name: name, email: email, exp: exp, skills: skills.join(', '), edu: edu, notes: notes };
  }

  // ── Add candidate ─────────────────────────────────────────────────
  get('add-btn').addEventListener('click', function () { addCandidate({}); });

  function addCandidate(pre) {
    pre = pre || {};
    candCount++;

    var card = document.createElement('div');
    card.className = 'cand-card';
    card.innerHTML =
      '<div class="cand-card-header">' +
        '<span class="cand-title">Candidate <span class="cand-num">' + candCount + '</span></span>' +
        '<div class="cand-header-actions">' +
          '<label class="upload-label">📎 Upload Resume (PDF/TXT)<input type="file" class="c-file" accept=".pdf,.txt" style="display:none"/></label>' +
          '<span class="parse-status"></span>' +
          '<button type="button" class="remove-btn">✕</button>' +
        '</div>' +
      '</div>' +
      '<div class="cand-body">' +
        '<div class="form-row3">' +
          '<div class="form-group"><label>Full Name <span class="req">*</span></label>' +
            '<input class="c-name" type="text" placeholder="Jane Doe" value="' + esc(pre.name || '') + '"/></div>' +
          '<div class="form-group"><label>Years of Experience <span class="req">*</span></label>' +
            '<input class="c-exp" type="number" min="0" max="50" placeholder="4" value="' + esc(String(pre.exp || '')) + '"/></div>' +
          '<div class="form-group"><label>Education Level</label>' +
            '<select class="c-edu">' +
              '<option value="">— Select —</option>' +
              '<option value="PhD"' + (pre.edu === 'PhD' ? ' selected' : '') + '>PhD</option>' +
              '<option value="Masters"' + (pre.edu === 'Masters' ? ' selected' : '') + '>Masters</option>' +
              '<option value="Bachelors"' + (pre.edu === 'Bachelors' ? ' selected' : '') + '>Bachelors</option>' +
              '<option value="Diploma"' + (pre.edu === 'Diploma' ? ' selected' : '') + '>Diploma</option>' +
              '<option value="Other"' + (pre.edu === 'Other' ? ' selected' : '') + '>Other</option>' +
            '</select></div>' +
        '</div>' +
        '<div class="form-group"><label>Skills <span class="req">*</span> <span class="hint">— comma separated</span></label>' +
          '<input class="c-skills" type="text" placeholder="e.g. Python, SQL, TensorFlow, AWS" value="' + esc(pre.skills || '') + '"/></div>' +
        '<div class="form-group"><label>Email <span class="hint">— optional</span></label>' +
          '<input class="c-email" type="text" placeholder="jane@example.com" value="' + esc(pre.email || '') + '"/></div>' +
        '<div class="form-group"><label>Notes / Summary <span class="hint">— optional</span></label>' +
          '<textarea class="c-notes" rows="2" placeholder="Brief background or highlights…">' + esc(pre.notes || '') + '</textarea></div>' +
      '</div>';

    // Remove
    card.querySelector('.remove-btn').addEventListener('click', function () {
      card.remove();
      renumber();
    });

    // File upload → auto-fill
    var fileInput  = card.querySelector('.c-file');
    var statusSpan = card.querySelector('.parse-status');

    card.querySelector('.upload-label').addEventListener('click', function () {
      fileInput.click();
    });

    fileInput.addEventListener('change', function () {
      var file = fileInput.files[0];
      if (!file) return;
      statusSpan.textContent = '⏳ Parsing…';
      statusSpan.className   = 'parse-status parsing';
      extractText(file).then(function (text) {
        var parsed = parseResume(text, file.name);
        if (parsed.name)   card.querySelector('.c-name').value   = parsed.name;
        if (parsed.exp)    card.querySelector('.c-exp').value    = parsed.exp;
        if (parsed.skills) card.querySelector('.c-skills').value = parsed.skills;
        if (parsed.email)  card.querySelector('.c-email').value  = parsed.email;
        if (parsed.notes)  card.querySelector('.c-notes').value  = parsed.notes;
        if (parsed.edu) {
          var sel = card.querySelector('.c-edu');
          for (var i = 0; i < sel.options.length; i++) {
            sel.options[i].selected = sel.options[i].value === parsed.edu;
          }
        }
        statusSpan.textContent = '✅ Auto-filled from resume';
        statusSpan.className   = 'parse-status ok';
      }).catch(function () {
        statusSpan.textContent = '⚠️ Could not parse file';
        statusSpan.className   = 'parse-status err';
      });
    });

    get('candidates-wrap').appendChild(card);
  }

  function renumber() {
    var cards = document.querySelectorAll('.cand-card');
    for (var i = 0; i < cards.length; i++) {
      cards[i].querySelector('.cand-num').textContent = i + 1;
    }
  }

  // Start with 2 blank candidates
  addCandidate({});
  addCandidate({});

  // ── Scoring ───────────────────────────────────────────────────────
  var EDU_W = { 'PhD': 1.0, 'Masters': 0.85, 'Bachelors': 0.7, 'Diploma': 0.5, 'Other': 0.4, '': 0.4 };

  function skillMatchRatio(candSkills, reqSkills) {
    if (!reqSkills.length) return 1;
    var matched = reqSkills.filter(function (s) { return candSkills.indexOf(s) !== -1; });
    return matched.length / reqSkills.length;
  }

  function calcScore(cand, reqSkills, maxExp) {
    var smr  = skillMatchRatio(cand.skillsArr, reqSkills);
    var expr = maxExp > 0 ? Math.min(cand.exp / maxExp, 1) : 0;
    var edu  = EDU_W[cand.edu] !== undefined ? EDU_W[cand.edu] : 0.4;
    return 0.50 * smr + 0.35 * expr + 0.15 * edu;
  }

  // ── Calculate ─────────────────────────────────────────────────────
  get('calc-btn').addEventListener('click', calculate);

  function calculate() {
    hideErr();

    var jobTitle  = get('job-title').value.trim();
    var jobExpRaw = get('job-exp').value.trim();
    var reqSkills = parseList(get('job-skills').value);

    if (!jobTitle)          return showErr('Please enter a Job Title.');
    if (!reqSkills.length)  return showErr('Please enter at least one Required Skill.');

    var minExp = parseFloat(jobExpRaw) || 0;
    var cards  = document.querySelectorAll('.cand-card');
    if (!cards.length) return showErr('Please add at least one candidate.');

    var candidates = [];
    for (var i = 0; i < cards.length; i++) {
      var card   = cards[i];
      var name   = card.querySelector('.c-name').value.trim();
      var expVal = card.querySelector('.c-exp').value.trim();
      var edu    = card.querySelector('.c-edu').value;
      var skills = card.querySelector('.c-skills').value.trim();
      var email  = card.querySelector('.c-email').value.trim();
      var notes  = card.querySelector('.c-notes').value.trim();
      var num    = card.querySelector('.cand-num').textContent;

      if (!name)        return showErr('Enter a name for Candidate #' + num + '.');
      if (expVal === '') return showErr('Enter experience years for "' + name + '".');
      if (!skills)      return showErr('Enter skills for "' + name + '".');

      candidates.push({
        name: name, exp: parseFloat(expVal) || 0, edu: edu,
        skillsArr: parseList(skills), skillsRaw: skills,
        email: email, notes: notes
      });
    }

    var maxExp = Math.max.apply(null, candidates.map(function (c) { return c.exp; }).concat([1]));

    var scored = candidates.map(function (c) {
      var score         = calcScore(c, reqSkills, maxExp);
      var smr           = skillMatchRatio(c.skillsArr, reqSkills);
      var matchedSkills = reqSkills.filter(function (s) { return c.skillsArr.indexOf(s) !== -1; });
      var missingSkills = reqSkills.filter(function (s) { return c.skillsArr.indexOf(s) === -1; });
      var extraSkills   = c.skillsArr.filter(function (s) { return reqSkills.indexOf(s) === -1; });
      return Object.assign({}, c, { score: score, smr: smr, matchedSkills: matchedSkills, missingSkills: missingSkills, extraSkills: extraSkills });
    });

    scored.sort(function (a, b) { return b.score - a.score; });
    renderResults(scored, reqSkills, jobTitle, minExp, maxExp);
  }

  // ── Render results ────────────────────────────────────────────────
  function renderResults(scored, reqSkills, jobTitle, minExp, maxExp) {
    get('results-summary').innerHTML =
      '<div class="summary-chips">' +
        '<span class="chip">🎯 ' + esc(jobTitle) + '</span>' +
        '<span class="chip">👥 ' + scored.length + ' candidate' + (scored.length !== 1 ? 's' : '') + '</span>' +
        '<span class="chip">🔧 ' + reqSkills.length + ' required skill' + (reqSkills.length !== 1 ? 's' : '') + '</span>' +
        '<span class="chip">⏱ Min ' + minExp + ' yrs exp</span>' +
      '</div>';

    var list = get('results-list');
    list.innerHTML = '';

    scored.forEach(function (c, i) {
      var rank     = i + 1;
      var pct      = Math.round(c.score * 100);
      var smPct    = Math.round(c.smr * 100);
      var expPct   = Math.round(Math.min(c.exp / maxExp, 1) * 100);
      var eduVal   = EDU_W[c.edu] !== undefined ? EDU_W[c.edu] : 0.4;
      var eduPct   = Math.round(eduVal * 100);
      var medal    = rank === 1 ? '🥇' : rank === 2 ? '🥈' : rank === 3 ? '🥉' : '#' + rank;
      var color    = pct >= 80 ? 'var(--green)' : pct >= 60 ? 'var(--accent)' : pct >= 40 ? 'var(--yellow)' : 'var(--red)';
      var grade    = pct >= 80 ? 'Excellent' : pct >= 60 ? 'Good' : pct >= 40 ? 'Average' : 'Poor';
      var rankCls  = rank <= 3 ? 'rank-' + rank : '';
      var meetsExp = c.exp >= minExp;

      var matchedTags = c.matchedSkills.map(function (s) { return '<span class="tag matched">✓ ' + esc(s) + '</span>'; }).join('');
      var missingTags = c.missingSkills.map(function (s) { return '<span class="tag missing">✗ ' + esc(s) + '</span>'; }).join('');
      var extraTags   = c.extraSkills.slice(0, 6).map(function (s) { return '<span class="tag extra">' + esc(s) + '</span>'; }).join('');
      var emailHtml   = c.email ? '<span class="info-chip">✉️ ' + esc(c.email) + '</span>' : '';
      var eduHtml     = c.edu   ? '<span class="info-chip">🎓 ' + esc(c.edu) + '</span>' : '';
      var notesHtml   = c.notes ? '<div class="cand-notes">"' + esc(c.notes.slice(0, 200)) + '…"</div>' : '';

      var html =
        '<div class="result-card ' + rankCls + '">' +
          '<div class="rc-left">' +
            '<div class="rc-medal">' + medal + '</div>' +
            '<div class="rc-donut-wrap">' +
              '<svg viewBox="0 0 36 36">' +
                '<circle cx="18" cy="18" r="15.9" fill="none" stroke="rgba(255,255,255,.06)" stroke-width="3.5"/>' +
                '<circle cx="18" cy="18" r="15.9" fill="none" stroke="' + color + '" stroke-width="3.5"' +
                  ' stroke-dasharray="' + pct + ' ' + (100 - pct) + '" stroke-dashoffset="25" stroke-linecap="round"/>' +
              '</svg>' +
              '<div class="rc-donut-inner"><span class="rc-pct" style="color:' + color + '">' + pct + '%</span></div>' +
            '</div>' +
            '<div class="rc-grade" style="color:' + color + '">' + grade + '</div>' +
          '</div>' +
          '<div class="rc-body">' +
            '<div class="rc-name-row">' +
              '<h3>' + esc(c.name) + '</h3>' +
              '<div class="rc-chips">' +
                '<span class="info-chip ' + (meetsExp ? 'chip-ok' : 'chip-warn') + '">⏱ ' + c.exp + ' yr' + (c.exp !== 1 ? 's' : '') + ' ' + (meetsExp ? '✓' : '⚠ below min') + '</span>' +
                eduHtml + emailHtml +
              '</div>' +
            '</div>' +
            '<div class="rc-bars">' +
              '<div class="mini-bar-row"><span class="mini-lbl">Skill Match</span><div class="mini-bg"><div class="mini-fill" style="width:' + smPct + '%;background:' + color + '"></div></div><span class="mini-val">' + smPct + '%</span></div>' +
              '<div class="mini-bar-row"><span class="mini-lbl">Experience</span><div class="mini-bg"><div class="mini-fill" style="width:' + expPct + '%;background:var(--accent)"></div></div><span class="mini-val">' + expPct + '%</span></div>' +
              '<div class="mini-bar-row"><span class="mini-lbl">Education</span><div class="mini-bg"><div class="mini-fill" style="width:' + eduPct + '%;background:var(--yellow)"></div></div><span class="mini-val">' + eduPct + '%</span></div>' +
            '</div>' +
            '<div class="rc-tags">' + matchedTags + missingTags + (extraTags ? '<span class="tag-sep">also:</span>' + extraTags : '') + '</div>' +
            notesHtml +
          '</div>' +
        '</div>';

      list.insertAdjacentHTML('beforeend', html);
    });

    get('sec-results').classList.remove('hidden');
    get('sec-results').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  // ── Reset ─────────────────────────────────────────────────────────
  get('reset-btn').addEventListener('click', function () {
    ['job-title', 'job-exp', 'job-skills', 'job-desc'].forEach(function (id) { get(id).value = ''; });
    get('candidates-wrap').innerHTML = '';
    candCount = 0;
    addCandidate({});
    addCandidate({});
    get('sec-results').classList.add('hidden');
    get('results-list').innerHTML = '';
    hideErr();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });

  // ── Error helpers ─────────────────────────────────────────────────
  function showErr(msg) {
    var e = get('calc-error');
    e.textContent = msg;
    e.classList.remove('hidden');
  }
  function hideErr() {
    get('calc-error').classList.add('hidden');
  }

});
