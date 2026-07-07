/* src/ethnogen_nexus/api/static/app.js */

document.addEventListener('DOMContentLoaded', () => {
    // Dom Elements
    const themeToggle = document.getElementById('theme-toggle');
    const navLinks = document.querySelectorAll('.nav-link');
    const viewSections = document.querySelectorAll('.view-section');
    const detailsPanel = document.getElementById('details-panel');
    const detailsBackdrop = document.getElementById('details-backdrop');
    const panelCloseBtn = document.getElementById('panel-close-btn');
    const funnelForm = document.getElementById('funnel-form');

    // ---------------------------------------------------------------------
    // Formatting / null-safety helpers
    // Backend JSON fields (predicted_pkd, vina_docking_score, qed_score, etc.)
    // may legitimately be null — these helpers stop that from crashing the UI
    // and stop falsy-but-valid values like 0 from being silently overwritten.
    // ---------------------------------------------------------------------
    function num(value, fallback = 0) {
        return (typeof value === 'number' && !isNaN(value)) ? value : fallback;
    }

    function fmtNum(value, decimals = 2, fallback = '--') {
        return (typeof value === 'number' && !isNaN(value)) ? value.toFixed(decimals) : fallback;
    }

    function fmtText(value, fallback = '—') {
        return (value !== null && value !== undefined && String(value).trim() !== '') ? value : fallback;
    }

    function escapeHtml(value) {
        if (value === null || value === undefined) return '';
        return String(value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    // Vina docking score color-coding: <= -8.0 strong, -6.0 to -7.9 moderate, > -6.0 weak
    function getVinaScoreClass(score) {
        if (typeof score !== 'number' || isNaN(score)) return 'vina-na';
        if (score <= -8.0) return 'vina-good';
        if (score <= -6.0) return 'vina-mid';
        return 'vina-poor';
    }

    function vinaScoreHtml(score) {
        const cls = getVinaScoreClass(score);
        const text = fmtNum(score, 2);
        return `<span class="vina-score ${cls}">${text}</span>`;
    }

    // Active-learning status badge classification — robust to any VERIFIED_*/ANOMALY_*/PENDING_* variant
    function getStatusBadgeClass(status) {
        const s = (status || '').toUpperCase();
        if (s.includes('QUARANTINE') || s.includes('ANOMALY')) return 'badge-quarantine';
        if (s.includes('VERIFIED')) return 'badge-verified';
        return 'badge-pending';
    }

    function displayStatus(status) {
        return fmtText(status, 'UNKNOWN').toString().replace(/_/g, ' ');
    }

    // Highlights the active row within a single table body (one selection per table)
    function setSelectedRow(tr, tableBody) {
        tableBody.querySelectorAll('tr.selected').forEach(el => el.classList.remove('selected'));
        tr.classList.add('selected');
        tr.classList.remove('row-flash');
        // Force reflow so the animation can restart on repeated clicks of the same row
        void tr.offsetWidth;
        tr.classList.add('row-flash');
    }

    // Makes a dynamically-created row keyboard accessible (Enter / Space activates it)
    function makeRowAccessible(tr, onActivate) {
        tr.setAttribute('tabindex', '0');
        tr.setAttribute('role', 'button');
        tr.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                onActivate();
            }
        });
    }

    function closeDetailsPanel() {
        detailsPanel.classList.remove('open');
        if (detailsBackdrop) detailsBackdrop.classList.remove('visible');
    }

    function openDetailsPanel() {
        detailsPanel.classList.add('open');
        if (detailsBackdrop) detailsBackdrop.classList.add('visible');
    }

    // Tab view switching
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const view = link.getAttribute('data-view');
            
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');

            viewSections.forEach(sec => {
                sec.classList.remove('active');
                if (sec.id === `view-${view}`) {
                    sec.classList.add('active');
                }
            });

            // Load data for selected view
            if (view === 'seeds') loadSeeds();
            if (view === 'ledger') loadLedger();
            if (view === 'quarantine') loadQuarantine();
            if (view === 'synergy') loadSynergy();
        });
    });

    // Toggle Details Panel
    panelCloseBtn.addEventListener('click', () => {
        closeDetailsPanel();
    });

    if (detailsBackdrop) {
        detailsBackdrop.addEventListener('click', () => {
            closeDetailsPanel();
        });
    }

    // Close the panel on Escape, wherever focus is
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && detailsPanel.classList.contains('open')) {
            closeDetailsPanel();
        }
    });

    // ---------------------------------------------------------------------
    // Race-condition guards
    // tableControllers: aborts an in-flight table fetch if the user switches
    //   tabs (or re-clicks the same tab) before it resolves.
    // detailController / detailRequestToken: guards the details drawer so
    //   rapid row-clicking can never let a stale response overwrite a newer one.
    // ---------------------------------------------------------------------
    const tableControllers = { seeds: null, ledger: null, quarantine: null, synergy: null };
    let detailController = null;
    let detailRequestToken = 0;
    let activeViewer = null;

    // Theme Switcher (Nord Light / Deep Obsidian Dark)
    themeToggle.addEventListener('click', () => {
        const htmlElement = document.documentElement;
        const currentTheme = htmlElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        htmlElement.setAttribute('data-theme', newTheme);
    });

    // Initiate Screen Form Submission
    if (funnelForm) {
        funnelForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const payload = {
                smiles_list: [document.getElementById('seed_smiles').value],
                botanical_precursor: document.getElementById('botanical_precursor').value,
                seed_name: document.getElementById('seed_name').value,
                seed_smiles: document.getElementById('seed_smiles').value,
                target_pdb_id: document.getElementById('target_pdb_id').value,
                target_protein_name: document.getElementById('target_protein_name').value,
                metalloprotein_flag: document.getElementById('metalloprotein_flag').checked,
                is_cns_target: document.getElementById('is_cns_target').checked
            };

            try {
                const response = await fetch('/api/run-funnel', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                const data = await response.json();
                alert(data.message || 'Pipeline started successfully!');
            } catch (err) {
                console.error(err);
                alert('Failed to initiate virtual screen.');
            }
        });
    }

    // Load dynamic seeds
    async function loadSeeds() {
        const tableBody = document.querySelector('#seeds-table tbody');
        tableBody.innerHTML = '<tr><td colspan="3">Loading seeds...</td></tr>';

        if (tableControllers.seeds) tableControllers.seeds.abort();
        const controller = new AbortController();
        tableControllers.seeds = controller;

        try {
            const res = await fetch('/api/ayur-seeds', { signal: controller.signal });
            const data = await res.json();
            if (controller.signal.aborted) return;

            tableBody.innerHTML = '';
            const results = (data && Array.isArray(data.results)) ? data.results : [];
            if (results.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="3">No seeds found.</td></tr>';
                return;
            }
            results.forEach(seed => {
                const tr = document.createElement('tr');
                const smiles = fmtText(seed.smiles, '—');
                tr.innerHTML = `
                    <td><strong>${escapeHtml(fmtText(seed.name, 'Unnamed'))}</strong></td>
                    <td>${escapeHtml(fmtText(seed.source_plant, 'Unknown'))}</td>
                    <td class="mono" title="${escapeHtml(smiles)}">${escapeHtml(smiles)}</td>
                `;
                tr.addEventListener('click', () => {
                    setSelectedRow(tr, tableBody);
                    showSeedDetails(seed);
                });
                makeRowAccessible(tr, () => { setSelectedRow(tr, tableBody); showSeedDetails(seed); });
                tableBody.appendChild(tr);
            });
        } catch (err) {
            if (err.name === 'AbortError') return;
            tableBody.innerHTML = '<tr><td colspan="3">Error loading seeds.</td></tr>';
        }
    }

    // Load dynamic ledger
    async function loadLedger() {
        const tableBody = document.querySelector('#ledger-table tbody');
        tableBody.innerHTML = '<tr><td colspan="7">Loading ledger...</td></tr>';

        if (tableControllers.ledger) tableControllers.ledger.abort();
        const controller = new AbortController();
        tableControllers.ledger = controller;

        try {
            const res = await fetch('/api/ledger', { signal: controller.signal });
            const data = await res.json();
            if (controller.signal.aborted) return;

            tableBody.innerHTML = '';
            const results = (data && Array.isArray(data.results)) ? data.results : [];
            if (results.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="7">No molecules logged in ledger yet.</td></tr>';
                return;
            }
            results.forEach(row => {
                const tr = document.createElement('tr');
                const statusClass = getStatusBadgeClass(row.al_status);
                const smiles = fmtText(row.canonical_smiles, '—');
                tr.innerHTML = `
                    <td class="mono" title="${escapeHtml(fmtText(row.molecule_id, ''))}">${escapeHtml(fmtText(row.molecule_id))}</td>
                    <td>
                        <strong>${escapeHtml(fmtText(row.seed_name, 'Unnamed seed'))}</strong><br>
                        <span class="text-secondary" style="font-size: 0.78rem; color: var(--text-secondary);">${escapeHtml(fmtText(row.botanical_precursor, 'Unknown precursor'))}</span>
                    </td>
                    <td class="mono">${escapeHtml(fmtText(row.target_pdb_id))}</td>
                    <td class="mono" title="${escapeHtml(smiles)}">${escapeHtml(smiles)}</td>
                    <td>${fmtNum(row.predicted_pkd, 2)}</td>
                    <td>${vinaScoreHtml(row.vina_docking_score)}</td>
                    <td><span class="badge ${statusClass}">${escapeHtml(displayStatus(row.al_status))}</span></td>
                `;
                tr.addEventListener('click', () => { setSelectedRow(tr, tableBody); showLedgerDetails(row); });
                makeRowAccessible(tr, () => { setSelectedRow(tr, tableBody); showLedgerDetails(row); });
                tableBody.appendChild(tr);
            });
        } catch (err) {
            if (err.name === 'AbortError') return;
            tableBody.innerHTML = '<tr><td colspan="7">Error loading discovery ledger.</td></tr>';
        }
    }

    // Load dynamic quarantine
    async function loadQuarantine() {
        const tableBody = document.querySelector('#quarantine-table tbody');
        tableBody.innerHTML = '<tr><td colspan="6">Loading quarantine queue...</td></tr>';

        if (tableControllers.quarantine) tableControllers.quarantine.abort();
        const controller = new AbortController();
        tableControllers.quarantine = controller;

        try {
            const res = await fetch('/api/quarantine', { signal: controller.signal });
            const data = await res.json();
            if (controller.signal.aborted) return;

            tableBody.innerHTML = '';
            const results = (data && Array.isArray(data.results)) ? data.results : [];
            if (results.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="6">Quarantine is clear. No anomalies detected.</td></tr>';
                return;
            }
            results.forEach(row => {
                const tr = document.createElement('tr');
                // Prefer the backend-computed divergence; fall back to a local estimate only if absent
                const divergence = (typeof row.prediction_divergence === 'number' && !isNaN(row.prediction_divergence))
                    ? row.prediction_divergence
                    : Math.abs(num(row.predicted_pkd) - Math.abs(num(row.vina_docking_score)));
                const smiles = fmtText(row.canonical_smiles, '—');

                tr.innerHTML = `
                    <td class="mono">${escapeHtml(fmtText(row.molecule_id))}</td>
                    <td class="mono" title="${escapeHtml(smiles)}">${escapeHtml(smiles)}</td>
                    <td>${fmtNum(row.predicted_pkd, 2)}</td>
                    <td>${vinaScoreHtml(row.vina_docking_score)}</td>
                    <td class="mono text-red">${fmtNum(divergence, 2)}</td>
                    <td class="td-actions">
                        <button class="btn-action btn-release" data-id="${escapeHtml(fmtText(row.molecule_id, ''))}">Release</button>
                        <button class="btn-action btn-discard" data-id="${escapeHtml(fmtText(row.molecule_id, ''))}">Discard</button>
                    </td>
                `;

                // Add event listeners for Release/Discard buttons
                tr.querySelector('.btn-release').addEventListener('click', (e) => {
                    e.stopPropagation();
                    resolveQuarantine(row.molecule_id, 'RELEASE');
                });
                tr.querySelector('.btn-discard').addEventListener('click', (e) => {
                    e.stopPropagation();
                    resolveQuarantine(row.molecule_id, 'DISCARD');
                });

                tr.addEventListener('click', () => { setSelectedRow(tr, tableBody); showLedgerDetails(row); });
                makeRowAccessible(tr, () => { setSelectedRow(tr, tableBody); showLedgerDetails(row); });
                tableBody.appendChild(tr);
            });
        } catch (err) {
            if (err.name === 'AbortError') return;
            tableBody.innerHTML = '<tr><td colspan="6">Error loading quarantine queue.</td></tr>';
        }
    }

    // Resolve quarantine action
    async function resolveQuarantine(moleculeId, action) {
        try {
            const res = await fetch('/api/quarantine/action', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ molecule_id: moleculeId, action: action })
            });
            const data = await res.json();
            alert(fmtText(data && data.message, 'Action completed.'));
            loadQuarantine();
        } catch (err) {
            alert('Failed to execute quarantine resolution.');
        }
    }

    // Load dynamic synergy pairs
    async function loadSynergy() {
        const tableBody = document.querySelector('#synergy-table tbody');
        tableBody.innerHTML = '<tr><td colspan="5">Loading synergy entourages...</td></tr>';

        if (tableControllers.synergy) tableControllers.synergy.abort();
        const controller = new AbortController();
        tableControllers.synergy = controller;

        try {
            const res = await fetch('/api/synergy', { signal: controller.signal });
            const data = await res.json();
            if (controller.signal.aborted) return;

            tableBody.innerHTML = '';
            const results = (data && Array.isArray(data.results)) ? data.results : [];
            if (results.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="5">No synergy pairs computed.</td></tr>';
                return;
            }
            results.forEach(row => {
                const tr = document.createElement('tr');
                const shieldProb = typeof row.xgboost_shield_prob === 'number' ? `${(row.xgboost_shield_prob * 100).toFixed(1)}%` : '--';
                tr.innerHTML = `
                    <td class="mono">${escapeHtml(fmtText(row.active_lead_id))}</td>
                    <td><strong>${escapeHtml(fmtText(row.adjuvant_name, 'Unknown'))}</strong></td>
                    <td>${shieldProb}</td>
                    <td><span class="badge badge-pending">${escapeHtml(fmtText(row.entourage_gate, 'N/A'))}</span></td>
                    <td><strong>${fmtNum(row.synergy_score, 3)}</strong></td>
                `;
                tableBody.appendChild(tr);
            });
        } catch (err) {
            if (err.name === 'AbortError') return;
            tableBody.innerHTML = '<tr><td colspan="5">Error loading synergy entourages.</td></tr>';
        }
    }

    // Details rendering helper for seeds
    async function showSeedDetails(seed) {
        openDetailsPanel();
        document.querySelector('.panel-header h3').textContent = fmtText(seed && seed.name, 'Seed');

        detailRequestToken++;
        const myToken = detailRequestToken;

        if (detailController) detailController.abort();
        const controller = new AbortController();
        detailController = controller;

        // Show placeholders for unavailable 3D model
        clearViewer();
        document.getElementById('3dmol-viewer').innerHTML = `
            <div class="viewer-placeholder">No structure file available for un-docked botanical seeds.</div>
        `;
        document.getElementById('viewer-controls').classList.add('hidden');

        // Fetch properties via RDKit service
        try {
            const smiles = (seed && seed.smiles) ? seed.smiles : '';
            const res = await fetch(`/api/seed-properties?smiles=${encodeURIComponent(smiles)}`, { signal: controller.signal });
            const props = await res.json();
            if (myToken !== detailRequestToken) return; // a newer row was clicked while this was in flight
            updateADMETGauges(props || {});
        } catch (err) {
            if (err.name === 'AbortError' || myToken !== detailRequestToken) return;
            resetADMETGauges();
        }

        if (myToken !== detailRequestToken) return;

        // Timeline fallback
        document.getElementById('s8-timeline').innerHTML = `
            <div class="timeline-empty">This is a natural botanical seed structure (0 chemical steps).</div>
        `;
        const synthBadge = document.getElementById('synthesis-status-badge');
        if (synthBadge) synthBadge.textContent = '';

        // Divergence fallback
        document.getElementById('div-egnn-val').textContent = '--';
        document.getElementById('div-vina-val').textContent = '--';
        document.getElementById('div-delta-val').textContent = '--';
        const dotPredReset = document.getElementById('div-dot-pred');
        const dotVinaReset = document.getElementById('div-dot-vina');
        const tensionLineReset = document.getElementById('div-tension-line');
        if (dotPredReset && dotVinaReset && tensionLineReset) {
            dotPredReset.style.left = '0%';
            dotVinaReset.style.left = '0%';
            tensionLineReset.style.left = '0%';
            tensionLineReset.style.width = '0%';
        }
    }

    // Details rendering helper for ledger/quarantine molecules
    function showLedgerDetails(row) {
        openDetailsPanel();
        document.querySelector('.panel-header h3').textContent = fmtText(row && row.molecule_id, 'Compound');

        detailRequestToken++;
        const myToken = detailRequestToken;

        if (detailController) detailController.abort();
        detailController = null; // 3Dmol uses its own internal transport, guarded below via token instead

        // Initialize 3Dmol (token-guarded so a stale PDB download can't render over a newer selection)
        init3DmolViewer(row.target_pdb_id, myToken);

        // Update ADMET — bound to the real schema fields (qed_score, fraction_sp3, logs_solubility, sa_score)
        updateADMETGauges({
            qed: row.qed_score,
            fsp3: row.fraction_sp3,
            logs_solubility: row.logs_solubility,
            sa_score: row.sa_score
        });

        // Synthesis path status badge
        const synthBadge = document.getElementById('synthesis-status-badge');
        if (synthBadge) {
            if (row.synthesis_path_status) {
                synthBadge.textContent = displayStatus(row.synthesis_path_status);
                synthBadge.className = `badge ${getStatusBadgeClass(row.synthesis_path_status)}`;
            } else {
                synthBadge.textContent = '';
                synthBadge.className = 'badge badge-pending';
            }
        }

        // Update active learning divergence — use the backend's own prediction_divergence when present
        const egnn = num(row.predicted_pkd);
        const vina = num(row.vina_docking_score) ? Math.abs(num(row.vina_docking_score)) : 0;
        const delta = (typeof row.prediction_divergence === 'number' && !isNaN(row.prediction_divergence))
            ? row.prediction_divergence
            : Math.abs(egnn - vina);

        document.getElementById('div-egnn-val').textContent = fmtNum(row.predicted_pkd, 2);
        const vinaValEl = document.getElementById('div-vina-val');
        vinaValEl.innerHTML = vinaScoreHtml(row.vina_docking_score);
        document.getElementById('div-delta-val').textContent = fmtNum(delta, 2);

        // Scaling pKd values (0 to 10 scale) to percentage positions
        const predPercent = Math.min(Math.max((egnn / 10.0) * 100, 0), 100);
        const vinaPercent = Math.min(Math.max((vina / 10.0) * 100, 0), 100);

        const dotPred = document.getElementById('div-dot-pred');
        const dotVina = document.getElementById('div-dot-vina');
        const tensionLine = document.getElementById('div-tension-line');

        if (dotPred && dotVina && tensionLine) {
            dotPred.style.left = `${predPercent}%`;
            dotVina.style.left = `${vinaPercent}%`;

            const minPercent = Math.min(predPercent, vinaPercent);
            const maxPercent = Math.max(predPercent, vinaPercent);
            tensionLine.style.left = `${minPercent}%`;
            tensionLine.style.width = `${maxPercent - minPercent}%`;
        }

        // Render S-8 Retrosynthesis horizontal timeline
        renderRetrosynthesisTimeline(row);
    }

    // Initialize 3Dmol.js view. `token` guards against a slow PDB download finishing
    // after the user has already clicked on to a different molecule.
    function init3DmolViewer(pdbId, token) {
        const viewerEl = document.getElementById('3dmol-viewer');
        viewerEl.innerHTML = '';
        activeViewer = null;
        document.getElementById('viewer-controls').classList.remove('hidden');

        if (!pdbId) {
            viewerEl.innerHTML = `<div class="viewer-placeholder">No target PDB ID available for this compound.</div>`;
            document.getElementById('viewer-controls').classList.add('hidden');
            return;
        }

        try {
            const viewer = $3Dmol.createViewer(viewerEl, { backgroundColor: '#121519' });

            // Download protein cartoon structure from PDB
            $3Dmol.download(`pdb:${pdbId}`, viewer, {}, function() {
                // A newer row may have been selected while this download was in flight — discard it.
                if (token !== detailRequestToken) return;

                viewer.setStyle({}, { cartoon: { color: '#888888', opacity: 0.6 } });
                viewer.addSurface($3Dmol.SurfaceType.VDW, { opacity: 0.25, color: '#aaaaaa' }, {}, {});

                // Highlight ligand binding residues/HETATMs
                viewer.setStyle({ hetflag: true }, { stick: { colorscheme: 'yellowCarbon', radius: 0.2 } });
                viewer.zoomTo();

                // Gentle slow auto-rotation and floating loop
                viewer.spin(true, 0.1);

                viewer.render();
                activeViewer = viewer;
                // The drawer is still mid-slide-in at this point on first open; resize once
                // the CSS transform transition finishes so 3Dmol measures the final container size.
                requestAnimationFrame(() => viewer.resize());
            });
        } catch (err) {
            if (token !== detailRequestToken) return;
            viewerEl.innerHTML = `<div class="viewer-placeholder">3Dmol.js viewer failed to load.</div>`;
        }
    }

    function clearViewer() {
        activeViewer = null;
        document.getElementById('viewer-controls').classList.add('hidden');
    }

    // Keep the WebGL canvas correctly sized through the drawer's slide animation and window resizes
    detailsPanel.addEventListener('transitionend', (e) => {
        if (e.propertyName === 'transform' && activeViewer) {
            activeViewer.resize();
        }
    });
    window.addEventListener('resize', () => {
        if (activeViewer) activeViewer.resize();
    });

    // Render S-8 Timeline
    function renderRetrosynthesisTimeline(row) {
        const timelineEl = document.getElementById('s8-timeline');
        timelineEl.innerHTML = '';

        let steps = [];
        try {
            if (row.synthesis_recipe_json) {
                const parsed = JSON.parse(row.synthesis_recipe_json);
                if (Array.isArray(parsed)) steps = parsed;
            }
        } catch (e) {
            console.error('Failed to parse synthesis recipe.');
        }

        if (steps.length === 0) {
            timelineEl.innerHTML = `
                <div class="timeline-step active">
                    <div class="step-node">✓</div>
                    <div class="step-content">
                        <div class="step-title">Direct Ingestion</div>
                        <div class="step-desc">Compound extracted natively from precursor plant seed.</div>
                    </div>
                </div>
            `;
            return;
        }

        steps.forEach((step, idx) => {
            const stepDiv = document.createElement('div');
            stepDiv.className = `timeline-step active`;
            stepDiv.innerHTML = `
                <div class="step-node">${idx + 1}</div>
                <div class="step-content">
                    <div class="step-title">${escapeHtml(fmtText(step && step.reaction, 'LSF Reaction'))}</div>
                    <div class="step-desc">${escapeHtml(fmtText(step && step.details, 'Late-Stage Functionalization step.'))}</div>
                </div>
            `;
            timelineEl.appendChild(stepDiv);
        });
    }

    // ADMET utilities & Radar morphing — bound to real schema fields: qed_score, fraction_sp3,
    // logs_solubility, sa_score. (The schema has no logp field, so that axis was replaced.)
    function updateADMETGauges(props) {
        props = props || {};

        // QED: 0 to 1, higher = more drug-like
        const qed = num(props.qed, 0);
        document.getElementById('gauge-qed-fill').style.width = `${Math.min(Math.max(qed * 100, 0), 100)}%`;
        document.getElementById('gauge-qed-val').textContent = fmtNum(props.qed, 2);

        // Fsp3: 0 to 1, fraction of sp3-hybridized carbons
        const fsp3 = num(props.fsp3, 0);
        document.getElementById('gauge-fsp3-fill').style.width = `${Math.min(Math.max(fsp3 * 100, 0), 100)}%`;
        document.getElementById('gauge-fsp3-val').textContent = fmtNum(props.fsp3, 2);

        // ESOL LogS: typically -6 to 0, less negative = more soluble
        const logs = num(props.logs_solubility, -6.0);
        const logsPercent = Math.min(Math.max(((logs + 6.0) / 6.0) * 100, 0), 100);
        document.getElementById('gauge-esol-fill').style.width = `${logsPercent}%`;
        document.getElementById('gauge-esol-val').textContent = fmtNum(props.logs_solubility, 2);

        // SA Score: 1 (easy) to 10 (hard) — bar shows synthesizability ease, label shows raw score
        const sa = num(props.sa_score, 5.5);
        const saEase = Math.min(Math.max((10 - sa) / 9, 0), 1);
        document.getElementById('gauge-sa-fill').style.width = `${saEase * 100}%`;
        document.getElementById('gauge-sa-val').textContent = fmtNum(props.sa_score, 1);

        // Normalize factors for Radar Chart morphing (each 0–1, higher = better/more along that axis)
        const qedFactor = Math.min(Math.max(qed, 0), 1);
        const fsp3Factor = Math.min(Math.max(fsp3, 0), 1);
        const logsFactor = Math.min(Math.max((logs + 6) / 6, 0), 1);
        const saFactor = saEase;

        // Calculate dynamic SVG polygon points — axes: top=QED, right=Fsp3, bottom=ESOL, left=SA
        const ptQed = `50,${50 - 40 * qedFactor}`;
        const ptFsp3 = `${50 + 40 * fsp3Factor},50`;
        const ptEsol = `50,${50 + 40 * logsFactor}`;
        const ptSa = `${50 - 40 * saFactor},50`;

        const polyEl = document.getElementById('radar-poly');
        if (polyEl) {
            polyEl.setAttribute('points', `${ptQed} ${ptFsp3} ${ptEsol} ${ptSa}`);
        }
    }

    function resetADMETGauges() {
        document.getElementById('gauge-qed-fill').style.width = '0%';
        document.getElementById('gauge-qed-val').textContent = '--';
        document.getElementById('gauge-fsp3-fill').style.width = '0%';
        document.getElementById('gauge-fsp3-val').textContent = '--';
        document.getElementById('gauge-esol-fill').style.width = '0%';
        document.getElementById('gauge-esol-val').textContent = '--';
        document.getElementById('gauge-sa-fill').style.width = '0%';
        document.getElementById('gauge-sa-val').textContent = '--';

        const polyEl = document.getElementById('radar-poly');
        if (polyEl) {
            polyEl.setAttribute('points', '50,50 50,50 50,50 50,50');
        }
    }

    // --- Live Progress Funnel & Particle Rain Utilities ---
    let rainInterval = null;
    function startParticleRain() {
        const container = document.getElementById('particle-rain-container');
        if (!container) return;
        container.innerHTML = '';
        if (rainInterval) clearInterval(rainInterval);

        rainInterval = setInterval(() => {
            const particle = document.createElement('div');
            particle.className = 'particle';
            particle.style.left = `${Math.random() * 100}%`;
            particle.style.top = `-10px`;
            particle.style.animationDuration = `${1.0 + Math.random() * 1.5}s`;
            particle.style.backgroundColor = `rgba(93, 185, 150, ${0.3 + Math.random() * 0.7})`;
            container.appendChild(particle);

            setTimeout(() => {
                particle.remove();
            }, 2500);
        }, 100);
    }

    function stopParticleRain() {
        if (rainInterval) {
            clearInterval(rainInterval);
            rainInterval = null;
        }
        const container = document.getElementById('particle-rain-container');
        if (container) container.innerHTML = '';
    }

    function setFunnelStage(stage) {
        const fillEl = document.getElementById('funnel-track-fill');
        if (fillEl) {
            const fillWidth = ((stage - 1) / 7) * 100;
            fillEl.style.width = `${fillWidth}%`;
        }

        for (let i = 1; i <= 8; i++) {
            const ring = document.getElementById(`ring-s${i}`);
            if (!ring) continue;
            ring.classList.remove('active', 'passed', 'inactive');
            if (i < stage) {
                ring.classList.add('passed');
            } else if (i === stage) {
                ring.classList.add('active');
            } else {
                ring.classList.add('inactive');
            }
        }
    }

    // Trigger funnel simulations on screening submit
    if (funnelForm) {
        funnelForm.addEventListener('submit', () => {
            let stage = 1;
            setFunnelStage(stage);
            startParticleRain();
            
            const timer = setInterval(() => {
                stage++;
                if (stage <= 8) {
                    setFunnelStage(stage);
                    // Stop particle rain after S-4.5 (CPU filter gates completed)
                    if (stage > 4) {
                        stopParticleRain();
                    }
                } else {
                    clearInterval(timer);
                    // Reset all to passed/active states
                    setTimeout(() => {
                        for (let i = 1; i <= 8; i++) {
                            const ring = document.getElementById(`ring-s${i}`);
                            if (ring) ring.classList.add('passed');
                        }
                    }, 1000);
                }
            }, 2000);
        });
    }
});

