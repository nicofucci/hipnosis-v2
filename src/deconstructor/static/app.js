/* DECONSTRUCTOR — GOLD ARCHITECTURE: Frontend Logic */
const API = '/decompose';
let currentJobId = null;
let pollInterval = null;
let selectedMode = 'quick';
let audioCtx = null;
let stemSources = {};
let stemGains = {};
let masterGain = null;
let isPlaying = false;

// ─── UPLOAD ─────────────────────────────────────────────
const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');

dropZone.addEventListener('click', () => fileInput.click());
dropZone.addEventListener('dragover', e => { e.preventDefault(); dropZone.classList.add('drag-over'); });
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));
dropZone.addEventListener('drop', e => {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
    if (e.dataTransfer.files.length) startDecompose(e.dataTransfer.files[0]);
});
fileInput.addEventListener('change', e => {
    if (e.target.files.length) startDecompose(e.target.files[0]);
});

// Mode buttons
document.querySelectorAll('.mode-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.mode-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        selectedMode = btn.dataset.mode;
    });
});

async function startDecompose(file) {
    const form = new FormData();
    form.append('file', file);
    form.append('mode', selectedMode);

    document.getElementById('uploadFileName').textContent = file.name;
    showSection('progress');
    updateProgress(0, 'Uploading...');

    try {
        const res = await fetch(API, { method: 'POST', body: form });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Upload failed');
        currentJobId = data.job_id;
        document.getElementById('jobIdLabel').textContent = `Job: ${data.job_id}`;
        updateProgress(5, 'Queued...');
        startPolling();
    } catch (err) {
        updateProgress(0, `Error: ${err.message}`);
    }
}

function startPolling() {
    if (pollInterval) clearInterval(pollInterval);
    pollInterval = setInterval(async () => {
        try {
            const res = await fetch(`${API}/${currentJobId}`);
            const data = await res.json();
            updateProgress(data.progress, data.current_step);

            if (data.status === 'completed') {
                clearInterval(pollInterval);
                await loadResults();
            } else if (data.status === 'error') {
                clearInterval(pollInterval);
                updateProgress(0, `❌ ${data.current_step}`);
            }
        } catch (e) { console.error(e); }
    }, 1500);
}

function updateProgress(pct, label) {
    document.getElementById('progressFill').style.width = pct + '%';
    document.getElementById('progressPct').textContent = pct + '%';
    document.getElementById('progressStep').textContent = label;
}

// ─── RESULTS ────────────────────────────────────────────
async function loadResults() {
    try {
        const res = await fetch(`${API}/${currentJobId}/result`);
        const data = await res.json();
        renderStems(data.stems);
        renderAnalysis(data.original_analysis, 'original');
        renderAnalysis(data.analysis_summary, 'stems');
        renderTranscription(data.transcription);
        showSection('results');
        document.querySelector('.player-bar').classList.add('active');
    } catch (e) { console.error(e); }
}

function renderStems(stems) {
    const grid = document.getElementById('stemsGrid');
    grid.innerHTML = '';
    const colors = { vocals: '#00ff88', music: '#aa66ff', drums: '#ffaa33', bass: '#4488ff' };
    const icons = { vocals: '🎙️', music: '🎵', 'drums': '🥁', bass: '🎸' };

    for (const [name, path] of Object.entries(stems)) {
        if (!path) continue;
        const card = document.createElement('div');
        card.className = 'stem-card';
        card.innerHTML = `
      <div class="stem-header">
        <span class="stem-name">${icons[name] || '🔊'} ${name}</span>
        <div class="stem-controls">
          <div class="stem-toggle active" data-stem="${name}" onclick="toggleStem(this)"></div>
        </div>
      </div>
      <input type="range" min="0" max="100" value="80"
        oninput="setStemVolume('${name}', this.value/100)"
        style="accent-color:${colors[name] || 'var(--accent)'}">
      <div style="text-align:right;font-size:0.7rem;color:var(--text-secondary);margin-top:4px;">
        <a href="${API}/${currentJobId}/stem/${name}" download style="color:${colors[name]};text-decoration:none;">⬇ Download</a>
      </div>
    `;
        grid.appendChild(card);
    }
}

function renderAnalysis(analysis, type) {
    // type = 'original' or 'stems'
    const prefix = type === 'original' ? 'orig' : '';
    const m = analysis;

    // Metrics
    const setVal = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };

    if (type === 'original') {
        setVal('origSibilance', (m.sibilance_score * 100).toFixed(0) + '%');
        setVal('origDynRange', m.dynamic_range_db.toFixed(1) + ' dB');
        setVal('origBassEnergy', m.bass_energy.toFixed(4));
        setVal('origBrainwave', m.binaural?.brainwave_state || 'N/A');
        setVal('origBeatHz', (m.binaural?.beat_hz || 0).toFixed(2) + ' Hz');
        setVal('origCoherence', ((m.binaural?.phase_coherence || 0) * 100).toFixed(0) + '%');

        // Original spectrogram/waveform
        const origSpec = document.getElementById('origSpectrogramImg');
        const origWave = document.getElementById('origWaveformImg');
        if (origSpec) origSpec.src = `${API}/${currentJobId}/analysis/original_spectrogram`;
        if (origWave) origWave.src = `${API}/${currentJobId}/analysis/original_waveform`;

        // Original Band EQ
        renderBandBars(m.bands, 'origBandBars');

        // Original Solfeggio
        renderSolfeggio(m.solfeggio, 'origSolfeggioGrid');
    } else {
        setVal('metricSibilance', (m.sibilance_score * 100).toFixed(0) + '%');
        setVal('metricDynRange', m.dynamic_range_db.toFixed(1) + ' dB');
        setVal('metricBassEnergy', m.bass_energy.toFixed(4));
        setVal('metricBrainwave', m.binaural?.brainwave_state || 'N/A');
        setVal('metricBeatHz', (m.binaural?.beat_hz || 0).toFixed(2) + ' Hz');
        setVal('metricCoherence', ((m.binaural?.phase_coherence || 0) * 100).toFixed(0) + '%');

        // Stems spectrogram/waveform
        document.getElementById('spectrogramImg').src = `${API}/${currentJobId}/analysis/spectrogram`;
        document.getElementById('waveformImg').src = `${API}/${currentJobId}/analysis/waveform`;

        // Stems Band EQ
        renderBandBars(m.bands, 'bandBars');

        // Stems Solfeggio
        renderSolfeggio(m.solfeggio, 'solfeggioGrid');
    }

    // Voice Suggestions (from original analysis)
    if (type === 'original') {
        const sug = m.voice_suggestions || {};
        setVal('sugDeEsser', sug.de_esser || '-');
        setVal('sugEQ', sug.eq_low_cut || '-');
        setVal('sugComp', sug.compressor_ratio || '-');
    }
}

function renderBandBars(bands, containerId) {
    const barsEl = document.getElementById(containerId);
    if (!barsEl || !bands) return;
    barsEl.innerHTML = '';
    const maxE = Math.max(...Object.values(bands), 0.001);
    for (const [name, val] of Object.entries(bands)) {
        const pct = (val / maxE) * 100;
        const bar = document.createElement('div');
        bar.className = 'band-bar';
        bar.style.height = Math.max(pct, 3) + '%';
        bar.innerHTML = `<span class="label">${name.replace('_', ' ')}</span>`;
        barsEl.appendChild(bar);
    }
}

function renderSolfeggio(solfeggio, containerId) {
    const solfEl = document.getElementById(containerId);
    if (!solfEl) return;
    solfEl.innerHTML = '';
    (solfeggio || []).forEach(s => {
        const chip = document.createElement('span');
        chip.className = 'solf-chip' + (s.detected ? ' detected' : '');
        chip.textContent = `${s.frequency} Hz (${s.energy_db.toFixed(0)} dB)`;
        solfEl.appendChild(chip);
    });
}

function renderTranscription(trans) {
    const box = document.getElementById('transcriptionBox');
    if (!trans || !trans.segments || trans.segments.length === 0) {
        box.innerHTML = '<em style="color:var(--text-secondary);">No transcription available.</em>';
        return;
    }
    box.innerHTML = trans.segments.map(s =>
        `<span class="trans-segment"><span class="trans-time">[${fmtTime(s.start)}]</span>${s.text} </span>`
    ).join('');
}

function fmtTime(sec) {
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${m}:${s.toString().padStart(2, '0')}`;
}

// ─── AUDIO PLAYBACK (Web Audio API) ─────────────────────
async function initAudio() {
    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    masterGain = audioCtx.createGain();
    masterGain.connect(audioCtx.destination);
}

async function loadStemAudio(stemName) {
    const url = `${API}/${currentJobId}/stem/${stemName}`;
    const res = await fetch(url);
    const buf = await res.arrayBuffer();
    return audioCtx.decodeAudioData(buf);
}

async function playAll() {
    await initAudio();
    if (isPlaying) { stopAll(); return; }

    const stemNames = ['vocals', 'music', 'drums', 'bass'];
    for (const name of stemNames) {
        try {
            const buffer = await loadStemAudio(name);
            const source = audioCtx.createBufferSource();
            source.buffer = buffer;
            const gain = audioCtx.createGain();
            gain.gain.value = 0.8;
            source.connect(gain);
            gain.connect(masterGain);
            source.start(0);
            stemSources[name] = source;
            stemGains[name] = gain;
        } catch (e) { /* stem not available */ }
    }
    isPlaying = true;
    document.getElementById('playBtn').textContent = '⏸';
}

function stopAll() {
    Object.values(stemSources).forEach(s => { try { s.stop(); } catch (e) { } });
    stemSources = {};
    stemGains = {};
    isPlaying = false;
    document.getElementById('playBtn').textContent = '▶';
}

function toggleStem(el) {
    const name = el.dataset.stem;
    el.classList.toggle('active');
    const gain = stemGains[name];
    if (gain) gain.gain.value = el.classList.contains('active') ? 0.8 : 0;
}

function setStemVolume(name, val) {
    const gain = stemGains[name];
    if (gain) gain.gain.value = val;
}

// ─── VIZ TABS ───────────────────────────────────────────
document.querySelectorAll('.viz-tab').forEach(tab => {
    tab.addEventListener('click', () => {
        document.querySelectorAll('.viz-tab').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        const target = tab.dataset.viz;
        document.getElementById('spectrogramImg').style.display = target === 'spectrogram' ? 'block' : 'none';
        document.getElementById('waveformImg').style.display = target === 'waveform' ? 'block' : 'none';
    });
});

// ─── HELPERS ────────────────────────────────────────────
function showSection(name) {
    document.getElementById('progressSection').classList.toggle('active', name === 'progress');
    document.getElementById('resultsSection').classList.toggle('active', name === 'results');
}

// ─── FREQUENCY ADVISOR ──────────────────────────────────
async function getRecommendation() {
    const desc = document.getElementById('sessionDescription').value.trim();
    if (!desc) return alert('Describe tu sesión hipnótica primero');

    const btn = document.getElementById('advisorBtn');
    const resultDiv = document.getElementById('advisorResult');
    btn.disabled = true;
    btn.textContent = '🔄 Analizando...';
    resultDiv.className = 'advisor-result active';
    resultDiv.innerHTML = '<em>Analizando descripción...</em>';

    try {
        const res = await fetch(`${API}/advisor/recommend`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ description: desc }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Error');

        // Build recommendation UI
        const confPct = Math.round(data.confidence * 100);
        const confColor = confPct >= 70 ? '#00ff88' : confPct >= 50 ? '#ffd700' : '#ff4466';
        const themeTags = (data.detected_themes || []).map(t =>
            `<span class="theme-tag">${t}</span>`
        ).join('');

        resultDiv.innerHTML = `
            <div class="advisor-header">
                <span class="advisor-confidence" style="color:${confColor}">
                    ${confPct}% confianza
                </span>
                <div class="theme-tags">${themeTags}</div>
            </div>
            <div class="advisor-recommendation">
                <div class="advisor-rationale">${data.rationale.replace(/\n/g, '<br>')}</div>
                <div class="advisor-freqs">
                    <span class="freq-label">🧠 Preset:</span>
                    <strong>${data.preset}</strong>
                    &nbsp;|&nbsp;
                    <span class="freq-label">🎵 Solfeggio:</span>
                    <strong>${data.solfeggio.join(', ')} Hz</strong>
                </div>
            </div>
            <button class="apply-btn" onclick="applyRecommendation('${data.preset}', [${data.solfeggio}])">
                ✨ Aplicar Recomendación
            </button>
        `;
    } catch (err) {
        resultDiv.innerHTML = `<span style="color:var(--danger);">❌ ${err.message}</span>`;
    } finally {
        btn.disabled = false;
        btn.textContent = '🔮 Analizar';
    }
}

function applyRecommendation(preset, solfFreqs) {
    // Set preset selector
    const sel = document.getElementById('binauralPreset');
    if (sel) sel.value = preset;

    // Set solfeggio checkboxes
    document.querySelectorAll('#solfCheckboxes input').forEach(cb => {
        cb.checked = solfFreqs.includes(parseInt(cb.value));
    });

    // Visual feedback
    const status = document.getElementById('optStatus');
    status.textContent = `✨ Recomendación aplicada: ${preset} + [${solfFreqs.join(', ')}] Hz`;
    status.className = 'opt-status active success';

    // Scroll to optimization panel
    document.querySelector('.optimization-panel')?.scrollIntoView({ behavior: 'smooth' });
}

// ─── OPTIMIZATION PANEL ─────────────────────────────────
// Slider label updates
document.getElementById('binauralVol')?.addEventListener('input', e => {
    document.getElementById('binauralVolLabel').textContent = e.target.value + ' dB';
});
document.getElementById('solfVol')?.addEventListener('input', e => {
    document.getElementById('solfVolLabel').textContent = e.target.value + ' dB';
});

async function runOptimization() {
    if (!currentJobId) return alert('No job loaded');

    const btn = document.getElementById('optimizeBtn');
    const status = document.getElementById('optStatus');
    btn.disabled = true;
    btn.textContent = '⏳ Optimizando...';
    status.textContent = 'Procesando audio con binaural + solfeggio + mid/side...';
    status.className = 'opt-status active';

    // Gather selected solfeggio
    const solfFreqs = [];
    document.querySelectorAll('#solfCheckboxes input:checked').forEach(cb => {
        solfFreqs.push(parseInt(cb.value));
    });

    const body = {
        binaural_preset: document.getElementById('binauralPreset').value,
        binaural_volume_db: parseFloat(document.getElementById('binauralVol').value),
        solfeggio_freqs: solfFreqs,
        solfeggio_volume_db: parseFloat(document.getElementById('solfVol').value),
        center_voice: document.getElementById('centerVoice').checked,
    };

    try {
        const res = await fetch(`${API}/${currentJobId}/optimize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });
        const data = await res.json();

        if (!res.ok) throw new Error(data.detail || 'Optimization failed');

        const savedTo = data.saved_to || '';
        const filename = savedTo.split('/').pop() || '';
        status.innerHTML = `✅ Optimizado: ${data.steps?.join(' → ') || 'done'} (${data.duration_sec}s)<br>
            <strong style="color:#00ff88;">📂 Guardado en: ${filename}</strong><br>
            <small style="color:var(--text-secondary);">${savedTo}</small>`;
        status.className = 'opt-status active success';
        document.getElementById('downloadBtn').disabled = false;
    } catch (err) {
        status.textContent = `❌ Error: ${err.message}`;
        status.className = 'opt-status active error';
    } finally {
        btn.disabled = false;
        btn.textContent = '⚡ Optimizar Audio';
    }
}

async function downloadOptimized() {
    if (!currentJobId) return;
    // Use window.open — most reliable for large WAV files
    // Server sends Content-Disposition: attachment to force download
    window.open(`${API}/${currentJobId}/optimized`, '_blank');
    const status = document.getElementById('optStatus');
    status.textContent = '📥 Descarga iniciada — revisa tu carpeta de descargas';
    status.className = 'opt-status active success';
}

