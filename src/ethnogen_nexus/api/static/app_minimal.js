/* src/ethnogen_nexus/api/static/app_minimal.js */

document.addEventListener('DOMContentLoaded', () => {
    // Dom Elements
    const themeToggle = document.getElementById('theme-toggle');
    const navLinks = document.querySelectorAll('.nav-link');
    const viewSections = document.querySelectorAll('.view-section');
    const detailsPanel = document.getElementById('details-panel');
    const panelCloseBtn = document.getElementById('panel-close-btn');
    const funnelForm = document.getElementById('funnel-form');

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
        detailsPanel.classList.remove('open');
    });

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
        try {
            const res = await fetch('/api/ayur-seeds');
            const data = await res.json();
            tableBody.innerHTML = '';
            data.results.forEach(seed => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${seed.name}</strong></td>
                    <td>${seed.source_plant || 'Unknown'}</td>
                    <td class="mono">${seed.smiles}</td>
                `;
                tr.addEventListener('click', () => showSeedDetails(seed));
                tableBody.appendChild(tr);
            });
        } catch (err) {
            tableBody.innerHTML = '<tr><td colspan="3">Error loading seeds.</td></tr>';
        }
    }

    // Load dynamic ledger
    async function loadLedger() {
        const tableBody = document.querySelector('#ledger-table tbody');
        tableBody.innerHTML = '<tr><td colspan="6">Loading ledger...</td></tr>';
        try {
            const res = await fetch('/api/ledger');
            const data = await res.json();
            tableBody.innerHTML = '';
            if (data.results.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="6">No molecules logged in ledger yet.</td></tr>';
                return;
            }
            data.results.forEach(row => {
                const tr = document.createElement('tr');
                const statusClass = row.al_status === 'VERIFIED' ? 'badge-verified' : 
                                    (row.al_status === 'ANOMALY_QUARANTINE' ? 'badge-quarantine' : 'badge-pending');
                tr.innerHTML = `
                    <td class="mono">${row.molecule_id}</td>
                    <td>${row.botanical_precursor}</td>
                    <td class="mono">${row.target_pdb_id}</td>
                    <td>${row.predicted_pkd.toFixed(2)}</td>
                    <td>${row.vina_docking_score ? row.vina_docking_score.toFixed(2) : '--'}</td>
                    <td><span class="badge ${statusClass}">${row.al_status}</span></td>
                `;
                tr.addEventListener('click', () => showLedgerDetails(row));
                tableBody.appendChild(tr);
            });
        } catch (err) {
            tableBody.innerHTML = '<tr><td colspan="6">Error loading discovery ledger.</td></tr>';
        }
    }

    // Load dynamic quarantine
    async function loadQuarantine() {
        const tableBody = document.querySelector('#quarantine-table tbody');
        tableBody.innerHTML = '<tr><td colspan="6">Loading quarantine queue...</td></tr>';
        try {
            const res = await fetch('/api/quarantine');
            const data = await res.json();
            tableBody.innerHTML = '';
            if (data.results.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="6">Quarantine is clear. No anomalies detected.</td></tr>';
                return;
            }
            data.results.forEach(row => {
                const tr = document.createElement('tr');
                const divergence = Math.abs(row.predicted_pkd - (row.vina_docking_score ? Math.abs(row.vina_docking_score) : 0));
                tr.innerHTML = `
                    <td class="mono">${row.molecule_id}</td>
                    <td class="mono">${row.canonical_smiles}</td>
                    <td>${row.predicted_pkd.toFixed(2)}</td>
                    <td>${row.vina_docking_score ? row.vina_docking_score.toFixed(2) : '--'}</td>
                    <td class="mono text-red">${divergence.toFixed(2)}</td>
                    <td>
                        <button class="btn-action btn-release" data-id="${row.molecule_id}">Release</button>
                        <button class="btn-action btn-discard" data-id="${row.molecule_id}">Discard</button>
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

                tr.addEventListener('click', () => showLedgerDetails(row));
                tableBody.appendChild(tr);
            });
        } catch (err) {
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
            alert(data.message);
            loadQuarantine();
        } catch (err) {
            alert('Failed to execute quarantine resolution.');
        }
    }

    // Load dynamic synergy pairs
    async function loadSynergy() {
        const tableBody = document.querySelector('#synergy-table tbody');
        tableBody.innerHTML = '<tr><td colspan="5">Loading synergy entourages...</td></tr>';
        try {
            const res = await fetch('/api/synergy');
            const data = await res.json();
            tableBody.innerHTML = '';
            if (data.results.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="5">No synergy pairs computed.</td></tr>';
                return;
            }
            data.results.forEach(row => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td class="mono">${row.active_lead_id}</td>
                    <td><strong>${row.adjuvant_name}</strong></td>
                    <td>${(row.xgboost_shield_prob * 100).toFixed(1)}%</td>
                    <td><span class="badge badge-pending">${row.entourage_gate || 'N/A'}</span></td>
                    <td><strong>${row.synergy_score ? row.synergy_score.toFixed(3) : '--'}</strong></td>
                `;
                tableBody.appendChild(tr);
            });
        } catch (err) {
            tableBody.innerHTML = '<tr><td colspan="5">Error loading synergy entourages.</td></tr>';
        }
    }

    // Details rendering helper for seeds
    async function showSeedDetails(seed) {
        detailsPanel.classList.add('open');
        document.querySelector('.panel-header h3').textContent = seed.name;
        
        // Show placeholders for unavailable 3D model
        document.getElementById('3dmol-viewer').innerHTML = `
            <div class="viewer-placeholder">No structure file available for un-docked botanical seeds.</div>
        `;
        document.getElementById('viewer-controls').classList.add('hidden');

        // Fetch properties via RDKit service
        try {
            const res = await fetch(`/api/seed-properties?smiles=${encodeURIComponent(seed.smiles)}`);
            const props = await res.json();
            updateADMETGauges(props);
        } catch (err) {
            resetADMETGauges();
        }

        // Timeline fallback
        document.getElementById('s8-timeline').innerHTML = `
            <div class="timeline-empty">This is a natural botanical seed structure (0 chemical steps).</div>
        `;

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
        detailsPanel.classList.add('open');
        document.querySelector('.panel-header h3').textContent = row.molecule_id;

        // Initialize 3Dmol
        init3DmolViewer(row.target_pdb_id);

        // Update ADMET
        updateADMETGauges({
            qed: row.qed_score || 0.5,
            logp: row.fraction_sp3 ? row.fraction_sp3 * 5.0 : 2.5, // fallback approximation
            logs_solubility: row.logs_solubility || -3.5
        });

        // Update active learning divergence
        const egnn = row.predicted_pkd || 0;
        const vina = row.vina_docking_score ? Math.abs(row.vina_docking_score) : 0;
        const delta = Math.abs(egnn - vina);

        document.getElementById('div-egnn-val').textContent = egnn.toFixed(2);
        document.getElementById('div-vina-val').textContent = vina.toFixed(2);
        document.getElementById('div-delta-val').textContent = delta.toFixed(2);
        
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

    // Initialize 3Dmol.js view
    function init3DmolViewer(pdbId) {
        const viewerEl = document.getElementById('3dmol-viewer');
        viewerEl.innerHTML = '';
        document.getElementById('viewer-controls').classList.remove('hidden');

        try {
            const viewer = $3Dmol.createViewer(viewerEl, { backgroundColor: '#121519' });
            
            // Download protein cartoon structure from PDB
            $3Dmol.download(`pdb:${pdbId}`, viewer, {}, function() {
                viewer.setStyle({}, { cartoon: { color: '#888888', opacity: 0.6 } });
                viewer.addSurface($3Dmol.SurfaceType.VDW, { opacity: 0.25, color: '#aaaaaa' }, {}, {});
                
                // Highlight ligand binding residues/HETATMs
                viewer.setStyle({ hetflag: true }, { stick: { colorscheme: 'yellowCarbon', radius: 0.2 } });
                viewer.zoomTo();
                
                // Gentle slow auto-rotation and floating loop
                viewer.spin(true, 0.1);
                
                viewer.render();
            });
        } catch (err) {
            viewerEl.innerHTML = `<div class="viewer-placeholder">3Dmol.js viewer failed to load.</div>`;
        }
    }

    // Render S-8 Timeline
    function renderRetrosynthesisTimeline(row) {
        const timelineEl = document.getElementById('s8-timeline');
        timelineEl.innerHTML = '';

        let steps = [];
        try {
            if (row.synthesis_recipe_json) {
                steps = JSON.parse(row.synthesis_recipe_json);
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
                    <div class="step-title">${step.reaction || 'LSF Reaction'}</div>
                    <div class="step-desc">${step.details || 'Late-Stage Functionalization step.'}</div>
                </div>
            `;
            timelineEl.appendChild(stepDiv);
        });
    }

    // ADMET utilities & Radar morphing
    function updateADMETGauges(props) {
        // QED: 0 to 1
        const qed = props.qed || 0;
        document.getElementById('gauge-qed-fill').style.width = `${qed * 100}%`;
        document.getElementById('gauge-qed-val').textContent = qed.toFixed(2);

        // LogP: 0 to 6 scaled
        const logp = props.logp || 0;
        const logpPercent = Math.min(Math.max((logp / 6.0) * 100, 0), 100);
        document.getElementById('gauge-logp-fill').style.width = `${logpPercent}%`;
        document.getElementById('gauge-logp-val').textContent = logp.toFixed(2);

        // ESOL LogS: -6 to 0 scaled
        const logs = props.logs_solubility || -5.0;
        const logsPercent = Math.min(Math.max(((logs + 6.0) / 6.0) * 100, 0), 100);
        document.getElementById('gauge-esol-fill').style.width = `${logsPercent}%`;
        document.getElementById('gauge-esol-val').textContent = logs.toFixed(2);

        // Normalize factors for Radar Chart morphing
        const qedFactor = qed;
        const logpFactor = Math.max(0, Math.min((logp + 2) / 8, 1));
        const logsFactor = Math.max(0, Math.min((logs + 6) / 6, 1));
        const fsp3Factor = props.fsp3 || 0.4;

        // Calculate dynamic SVG polygon points
        const ptQed = `50,${50 - 40 * qedFactor}`;
        const ptLogp = `${50 + 40 * logpFactor},50`;
        const ptEsol = `50,${50 + 40 * logsFactor}`;
        const ptFsp3 = `${50 - 40 * fsp3Factor},50`;

        const polyEl = document.getElementById('radar-poly');
        if (polyEl) {
            polyEl.setAttribute('points', `${ptQed} ${ptLogp} ${ptEsol} ${ptFsp3}`);
        }
    }

    function resetADMETGauges() {
        document.getElementById('gauge-qed-fill').style.width = '0%';
        document.getElementById('gauge-qed-val').textContent = '--';
        document.getElementById('gauge-logp-fill').style.width = '0%';
        document.getElementById('gauge-logp-val').textContent = '--';
        document.getElementById('gauge-esol-fill').style.width = '0%';
        document.getElementById('gauge-esol-val').textContent = '--';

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

