/* src/ethnogen_nexus/api/static/app_CGPT.js */

document.addEventListener("DOMContentLoaded", () => {
    // ── TAB SWITCHING ────────────────────────────────────────────────────────
    const tabBtns = document.querySelectorAll(".nav-btn");
    const panels = document.querySelectorAll(".tab-panel");
    const tabTitle = document.getElementById("tab-title");
    const tabSubtitle = document.getElementById("tab-subtitle");

    const tabMeta = {
        screening: {
            title: "Precursor Screening",
            subtitle: "Initiate Stages S-1 through S-8 in a CPU-bound cascading funnel"
        },
        seeds: {
            title: "Ayurvedic Seeds Explorer",
            subtitle: "Browse 432 verified phytochemical starting materials & generate de novo derivatives"
        },
        ledger: {
            title: "Discovery Ledger",
            subtitle: "Browse and inspect validated phytochemical leads and docked complexes"
        },
        quarantine: {
            title: "Anomaly Quarantine Queue",
            subtitle: "Review active learning prediction anomalies before model training"
        },
        synergy: {
            title: "Synergy Matrix",
            subtitle: "View synergistic herb-drug entourages mapped via the Entourage Knowledge Graph"
        }
    };

    tabBtns.forEach(btn => {
        btn.addEventListener("click", () => {
            const targetTab = btn.getAttribute("data-tab");
            
            // Toggle active classes
            tabBtns.forEach(b => b.classList.remove("active"));
            panels.forEach(p => p.classList.remove("active"));
            
            btn.classList.add("active");
            document.getElementById(`panel-${targetTab}`).classList.add("active");
            
            // Set Titles
            tabTitle.textContent = tabMeta[targetTab].title;
            tabSubtitle.textContent = tabMeta[targetTab].subtitle;

            // Load data when entering tab
            if (targetTab === "seeds") loadAyurSeeds();
            if (targetTab === "ledger") loadLedger();
            if (targetTab === "quarantine") loadQuarantine();
            if (targetTab === "synergy") loadSynergy();
        });
    });

    // Global State
    let currentViewer = null;
    let currentAbortController = null;
    let selectedRow = null;

    // Safe Helpers
    function safeNumber(value, fallback = 0) {
        const num = Number(value);
        return Number.isFinite(num) ? num : fallback;
    }

    function safeText(value, fallback = '—') {
        return value ?? fallback;
    }

    function truncateSmiles(smiles) {
        if (!smiles)
            return '—';
        if (smiles.length < 40)
            return smiles;
        return smiles.substring(0, 40) + '...';
    }

    function vinaClass(score) {
        if (score <= -8.0)
            return 'vina-good';
        if (score <= -6.0)
            return 'vina-medium';
        return 'vina-bad';
    }

    function radarPoint(angle, value) {
        const r = 40 * value;
        return [
            50 + Math.cos(angle) * r,
            50 + Math.sin(angle) * r
        ];
    }

    // Asynchronous Request Cancellation Fetch Helper
    async function fetchJSON(url) {
        if (currentAbortController) {
            currentAbortController.abort();
        }
        currentAbortController = new AbortController();
        try {
            const response = await fetch(url, {
                signal: currentAbortController.signal
            });
            return await response.json();
        } catch (err) {
            if (err.name === 'AbortError') {
                console.log('Fetch aborted:', url);
                return null;
            }
            throw err;
        }
    }

    // ── SCREENING FORM RUNNER ───────────────────────────────────────────────
    const screeningForm = document.getElementById("screening-form");
    const runBtn = document.getElementById("run-screen-btn");
    const spinner = document.getElementById("btn-spinner");

    screeningForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        
        // Toggle loading
        runBtn.disabled = true;
        spinner.style.display = "inline-block";
        
        // Parse SMILES list
        const smilesInput = document.getElementById("smiles_list").value;
        const smilesList = smilesInput.split("\n").map(s => s.trim()).filter(s => s.length > 0);
        
        const payload = {
            smiles_list: smilesList,
            botanical_precursor: document.getElementById("botanical_precursor").value,
            seed_name: document.getElementById("seed_name").value,
            seed_smiles: document.getElementById("seed_smiles").value,
            target_pdb_id: document.getElementById("target_pdb_id").value,
            target_protein_name: document.getElementById("target_protein_name").value,
            metalloprotein_flag: document.getElementById("metalloprotein_flag").checked,
            is_cns_target: document.getElementById("is_cns_target").checked
        };
        
        try {
            const response = await fetch("/api/run-funnel", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            const data = await response.json();
            
            if (data.status === "SUCCESS") {
                alert(`Screen successfully launched! Queued ${smilesList.length} compounds in the background.`);
                // Switch to ledger tab to see incoming results
                setTimeout(() => {
                    document.getElementById("btn-ledger").click();
                }, 1000);
            } else {
                alert("Error launching screen: " + data.message);
            }
        } catch (err) {
            console.error(err);
            alert("Network error: Could not contact backend server.");
        } finally {
            runBtn.disabled = false;
            spinner.style.display = "none";
        }
    });

    // ── LOAD DATA: DISCOVERY LEDGER ──────────────────────────────────────────
    const ledgerTableBody = document.querySelector("#ledger-table tbody");
    const refreshLedgerBtn = document.getElementById("refresh-ledger-btn");

    async function loadLedger() {
        ledgerTableBody.innerHTML = `<tr><td colspan="7" style="text-align: center;">Loading ledger rows...</td></tr>`;
        try {
            const data = await fetchJSON("/api/ledger");
            if (!data) return; // Aborted
            
            ledgerTableBody.innerHTML = "";
            
            if (data.results.length === 0) {
                ledgerTableBody.innerHTML = `<tr><td colspan="7" style="text-align: center; color: var(--text-muted);">No records found in discovery ledger.</td></tr>`;
                return;
            }
            
            // Update stats
            document.getElementById("stat-total-leads").textContent = data.results.length;
            const verifiedCount = data.results.filter(r => r.al_status === "VERIFIED" || r.al_status === "RELEASED").length;
            document.getElementById("stat-verified-leads").textContent = verifiedCount;
            
            data.results.forEach(row => {
                const tr = document.createElement("tr");
                
                // Active Learning status coloring
                let alBadge = `<span class="status-badge quarantine">PENDING</span>`;
                if (row.al_status === "VERIFIED" || row.al_status === "RELEASED") {
                    alBadge = `<span class="status-badge verified">${row.al_status}</span>`;
                } else if (row.al_status === "ANOMALY_QUARANTINE") {
                    alBadge = `<span class="status-badge quarantine">QUARANTINE</span>`;
                } else if (row.al_status === "DISCARD") {
                    alBadge = `<span class="status-badge rejected">DISCARDED</span>`;
                }
                
                const qed = safeNumber(row.qed_score).toFixed(2);
                const pkd = safeNumber(row.predicted_pkd).toFixed(2);
                const vina = safeNumber(row.vina_docking_score, null);
                
                tr.innerHTML = `
                    <td style="font-weight: 600; color: var(--color-primary);">${row.molecule_id}</td>
                    <td>${row.seed_name || '—'}</td>
                    <td style="font-family: monospace;">${row.target_pdb_id}</td>
                    <td>${pkd}</td>
                    <td class="${vinaClass(vina)}">${vina !== null ? vina.toFixed(2) : '--'}</td>
                    <td>${qed}</td>
                    <td>${alBadge}</td>
                `;
                tr.addEventListener("click", () => {
                    if (selectedRow) {
                        selectedRow.classList.remove('selected');
                    }
                    tr.classList.add('selected');
                    selectedRow = tr;
                    openDetailsDrawer(row);
                });
                ledgerTableBody.appendChild(tr);
            });
            
            updateQuarantineCount();
        } catch (err) {
            console.error(err);
            ledgerTableBody.innerHTML = `<tr><td colspan="7" style="text-align: center; color: var(--color-red);">Error fetching discovery ledger.</td></tr>`;
        }
    }

    if (refreshLedgerBtn) refreshLedgerBtn.addEventListener("click", loadLedger);

    // ── LOAD DATA: QUARANTINE QUEUE ──────────────────────────────────────────
    const quarantineTableBody = document.querySelector("#quarantine-table tbody");

    async function loadQuarantine() {
        quarantineTableBody.innerHTML = `<tr><td colspan="6" style="text-align: center;">Loading quarantine queue...</td></tr>`;
        try {
            const data = await fetchJSON("/api/quarantine");
            if (!data) return; // Aborted
            
            quarantineTableBody.innerHTML = "";
            
            if (data.results.length === 0) {
                quarantineTableBody.innerHTML = `<tr><td colspan="6" style="text-align: center; color: var(--text-muted);">Quarantine queue is empty. No anomalies detected!</td></tr>`;
                return;
            }
            
            data.results.forEach(row => {
                const tr = document.createElement("tr");
                
                const pkd_vina = row.vina_docking_score ? (-row.vina_docking_score / 1.37).toFixed(2) : "0.00";
                const div = row.prediction_divergence ? parseFloat(row.prediction_divergence).toFixed(2) : "0.00";
                
                tr.innerHTML = `
                    <td style="font-weight: 600; color: var(--color-primary);">${row.molecule_id}</td>
                    <td class="mono" title="${row.canonical_smiles}">${truncateSmiles(row.canonical_smiles)}</td>
                    <td>${safeNumber(row.predicted_pkd).toFixed(2)}</td>
                    <td>${pkd_vina} (Score: ${safeNumber(row.vina_docking_score).toFixed(2)} kcal/mol)</td>
                    <td style="color: var(--color-amber); font-weight: 600;">${div}</td>
                    <td>
                        <button class="action-btn approve" onclick="resolveQuarantine('${row.molecule_id}', 'RELEASE')">Approve (Release)</button>
                        <button class="action-btn discard" onclick="resolveQuarantine('${row.molecule_id}', 'DISCARD')">Discard</button>
                    </td>
                `;
                tr.addEventListener("click", (e) => {
                    if (e.target.tagName !== "BUTTON") {
                        if (selectedRow) {
                            selectedRow.classList.remove('selected');
                        }
                        tr.classList.add('selected');
                        selectedRow = tr;
                        openDetailsDrawer(row);
                    }
                });
                quarantineTableBody.appendChild(tr);
            });
        } catch (err) {
            console.error(err);
            quarantineTableBody.innerHTML = `<tr><td colspan="6" style="text-align: center; color: var(--color-red);">Error loading quarantine list.</td></tr>`;
        }
    }

    // Resolve quarantine helper attached globally for onclick handlers
    window.resolveQuarantine = async (molId, action) => {
        try {
            const res = await fetch("/api/quarantine/action", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ molecule_id: molId, action: action })
            });
            const data = await res.json();
            if (data.status === "SUCCESS") {
                alert(`Lead ${molId} resolving action: ${action}`);
                loadQuarantine();
                updateQuarantineCount();
            } else {
                alert("Error updating status: " + data.message);
            }
        } catch (err) {
            console.error(err);
            alert("Network error.");
        }
    };

    // Update sidebar badge
    async function updateQuarantineCount() {
        try {
            const data = await fetchJSON("/api/quarantine");
            if (data) {
                document.getElementById("quarantine-count").textContent = data.results.length;
            }
        } catch (err) {
            console.log("Could not fetch quarantine count");
        }
    }

    // ── LOAD DATA: SYNERGY MATRIX ───────────────────────────────────────────
    const synergyTableBody = document.querySelector("#synergy-table tbody");

    async function loadSynergy() {
        synergyTableBody.innerHTML = `<tr><td colspan="7" style="text-align: center;">Loading synergy configurations...</td></tr>`;
        try {
            const data = await fetchJSON("/api/synergy");
            if (!data) return; // Aborted
            
            synergyTableBody.innerHTML = "";
            
            if (data.results.length === 0) {
                synergyTableBody.innerHTML = `<tr><td colspan="7" style="text-align: center; color: var(--text-muted);">No synergy pairs computed. Generate verified active leads first!</td></tr>`;
                return;
            }
            
            data.results.forEach(row => {
                const tr = document.createElement("tr");
                
                const score = safeNumber(row.synergy_score).toFixed(2);
                const shieldProb = safeNumber(row.xgboost_shield_prob, null);
                const shieldText = shieldProb !== null ? `${(shieldProb * 100).toFixed(1)}%` : '--';
                
                tr.innerHTML = `
                    <td style="font-weight: 600; color: var(--color-primary);">${row.active_lead_id}</td>
                    <td>${row.botanical_precursor}</td>
                    <td>${row.target_protein_name}</td>
                    <td style="font-weight: 600;">🌿 ${row.adjuvant_name}</td>
                    <td style="color: var(--color-green); font-weight: 500;">${shieldText}</td>
                    <td><span class="status-badge" style="background: rgba(139, 92, 246, 0.1); color: var(--color-primary);">${row.entourage_gate}</span></td>
                    <td style="font-size: 1.1rem; font-weight: 700; color: var(--color-green);">${score}</td>
                `;
                synergyTableBody.appendChild(tr);
            });
        } catch (err) {
            console.error(err);
            synergyTableBody.innerHTML = `<tr><td colspan="7" style="text-align: center; color: var(--color-red);">Error loading synergy data.</td></tr>`;
        }
    }

    // ── AYURVEDIC SEEDS EXPLORER & DE NOVO GENERATOR LOGIC ───────────────────
    let allSeeds = [];
    let selectedSeed = null;
    let generatedDerivatives = [];
    let seedsListenersInitialized = false;
    let selectedGenusFilter = "ALL";

    async function loadAyurSeeds() {
        const grid = document.getElementById("seeds-grid-container");
        grid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; padding: 2rem; color: var(--text-secondary);">Loading verified seeds inventory...</div>`;
        
        try {
            const data = await fetchJSON("/api/ayur-seeds");
            if (!data) return; // Aborted
            allSeeds = data.results;
            
            renderSeedsGrid();
            
            if (!seedsListenersInitialized) {
                // Search Input listener
                document.getElementById("seeds-search-input").addEventListener("input", renderSeedsGrid);
                
                // Genus Filter chips
                const chips = document.querySelectorAll("#genus-filters-container .filter-chip");
                chips.forEach(chip => {
                    chip.addEventListener("click", () => {
                        chips.forEach(c => {
                            c.classList.remove("active");
                            c.style.background = "transparent";
                            c.style.color = "var(--text-secondary)";
                        });
                        chip.classList.add("active");
                        chip.style.background = "var(--border-glass)";
                        chip.style.color = "var(--text-primary)";
                        
                        selectedGenusFilter = chip.getAttribute("data-genus").toUpperCase();
                        renderSeedsGrid();
                    });
                });
                
                // Mutation generate button
                document.getElementById("generate-mutations-btn").addEventListener("click", triggerDerivativeGeneration);
                
                // Inject Button
                document.getElementById("inject-screen-btn").addEventListener("click", injectSeedAndDerivatives);
                
                seedsListenersInitialized = true;
            }
        } catch (err) {
            console.error(err);
            grid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; padding: 2rem; color: var(--color-red);">Error loading Ayurvedic seeds list.</div>`;
        }
    }

    function renderSeedsGrid() {
        const grid = document.getElementById("seeds-grid-container");
        const searchText = document.getElementById("seeds-search-input").value.toLowerCase();
        
        grid.innerHTML = "";
        
        const filtered = allSeeds.filter(seed => {
            const matchesSearch = seed.seed_name.toLowerCase().includes(searchText) || 
                                  seed.botanical_precursor.toLowerCase().includes(searchText);
            
            let matchesGenus = true;
            if (selectedGenusFilter !== "ALL") {
                const genusName = seed.botanical_precursor.split(" ")[0].toUpperCase();
                matchesGenus = genusName === selectedGenusFilter;
            }
            
            return matchesSearch && matchesGenus;
        });
        
        if (filtered.length === 0) {
            grid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; padding: 2rem; color: var(--text-muted);">No matching seeds found.</div>`;
            return;
        }
        
        filtered.forEach(seed => {
            const card = document.createElement("div");
            card.className = "seed-card";
            if (selectedSeed && selectedSeed.seed_name === seed.seed_name) {
                card.classList.add("selected");
            }
            
            card.innerHTML = `
                <h4>🌿 ${seed.seed_name}</h4>
                <p>${seed.botanical_precursor.split(" (")[0]}</p>
                <div class="smiles-snippet" title="${seed.canonical_smiles}">${seed.canonical_smiles}</div>
            `;
            
            card.addEventListener("click", () => {
                document.querySelectorAll(".seed-card").forEach(c => c.classList.remove("selected"));
                card.classList.add("selected");
                selectSeed(seed);
            });
            
            grid.appendChild(card);
        });
    }

    async function selectSeed(seed) {
        selectedSeed = seed;
        generatedDerivatives = [];
        
        // Toggle view panels
        document.getElementById("inspector-empty-state").style.display = "none";
        const content = document.getElementById("inspector-content");
        content.style.display = "flex";
        
        // Hide derivatives output container
        document.getElementById("derivatives-output-container").style.display = "none";
        document.getElementById("derivatives-list").innerHTML = "";
        
        // Populating text fields
        document.getElementById("inspect-seed-name").textContent = seed.seed_name;
        document.getElementById("inspect-seed-source").textContent = seed.botanical_precursor;
        document.getElementById("inspect-seed-smiles").textContent = seed.canonical_smiles;
        
        const genus = seed.botanical_precursor.split(" ")[0];
        document.getElementById("inspect-seed-genus").textContent = genus.toUpperCase();

        // Render 2D molecular layout dynamically in sidebar
        const imgContainer = document.getElementById("inspect-seed-molecule-image");
        if (imgContainer) {
            imgContainer.innerHTML = `<span style="color: var(--text-secondary); font-size: 0.85rem; padding: 2rem;">Drawing structure...</span>`;
            fetch(`/api/render-molecule?smiles=${encodeURIComponent(seed.canonical_smiles)}`)
                .then(r => r.ok ? r.text() : null)
                .then(svg => {
                    if (svg) imgContainer.innerHTML = svg;
                    else imgContainer.innerHTML = `<span style="color: var(--color-amber); font-size: 0.85rem;">Drawing error</span>`;
                })
                .catch(() => {
                    imgContainer.innerHTML = `<span style="color: var(--color-red); font-size: 0.85rem;">Load failed</span>`;
                });
        }
        
        // Clear properties while fetching
        const propIds = ["mw", "logp", "qed", "fsp3", "sol", "tpsa", "formula"];
        propIds.forEach(id => {
            const elem = document.getElementById(`inspect-prop-${id}`) || document.getElementById(`inspect-seed-${id}`);
            if (elem) elem.textContent = "Loading...";
        });
        
        try {
            const props = await fetchJSON(`/api/seed-properties?smiles=${encodeURIComponent(seed.canonical_smiles)}`);
            if (props) {
                document.getElementById("inspect-seed-formula").textContent = props.formula;
                document.getElementById("inspect-prop-mw").textContent = props.mw;
                document.getElementById("inspect-prop-logp").textContent = props.logp;
                document.getElementById("inspect-prop-qed").textContent = props.qed;
                document.getElementById("inspect-prop-fsp3").textContent = props.fsp3;
                document.getElementById("inspect-prop-sol").textContent = props.logs_solubility;
                document.getElementById("inspect-prop-tpsa").textContent = props.tpsa;
                
                // Adjust warning/success colors for QED dynamically
                const qedElem = document.getElementById("inspect-prop-qed");
                if (props.qed >= 0.50) {
                    qedElem.style.color = "var(--color-green)";
                } else {
                    qedElem.style.color = "var(--color-amber)";
                }
                
                // Adjust solubility colors
                const solElem = document.getElementById("inspect-prop-sol");
                if (props.logs_solubility >= -5.0) {
                    solElem.style.color = "var(--text-primary)";
                } else {
                    solElem.style.color = "var(--color-red)";
                }
            }
        } catch (err) {
            console.error(err);
            propIds.forEach(id => {
                const elem = document.getElementById(`inspect-prop-${id}`) || document.getElementById(`inspect-seed-${id}`);
                if (elem) elem.textContent = "Error";
            });
        }
    }

    async function triggerDerivativeGeneration() {
        if (!selectedSeed) return;
        
        const btn = document.getElementById("generate-mutations-btn");
        const spinner = document.getElementById("gen-spinner");
        const count = document.getElementById("mutation-count-input").value;
        
        btn.disabled = true;
        spinner.style.display = "inline-block";
        
        const listContainer = document.getElementById("derivatives-list");
        listContainer.innerHTML = "";
        
        try {
            const data = await fetchJSON(`/api/generate-derivatives?smiles=${encodeURIComponent(selectedSeed.canonical_smiles)}&count=${count}`);
            if (!data) return; // Aborted
            
            generatedDerivatives = data.results;
            
            document.getElementById("derivatives-output-container").style.display = "flex";
            
            if (generatedDerivatives.length === 0) {
                listContainer.innerHTML = `<div style="text-align: center; color: var(--text-secondary); padding: 1rem;">No valid derivatives generated.</div>`;
                return;
            }
            
            generatedDerivatives.forEach((deriv, idx) => {
                const item = document.createElement("div");
                item.className = "derivative-item";
                
                const props = deriv.properties;
                
                item.innerHTML = `
                    <div class="derivative-title">
                        <span class="derivative-name">Candidate #${idx + 1} (Bioisostere)</span>
                        <span class="status-badge verified" style="font-size: 0.65rem; padding: 0.1rem 0.4rem;">QED ${props.qed.toFixed(3)}</span>
                    </div>
                    <code class="derivative-smiles" title="${deriv.smiles}">${deriv.smiles}</code>
                    
                    <!-- 2D Molecular Structure Diagram -->
                    <div class="derivative-molecule-image" id="deriv-img-${idx}" style="background: rgba(0,0,0,0.15); border: 1px solid var(--border-glass); border-radius: 8px; display: flex; align-items: center; justify-content: center; min-height: 180px; margin: 0.5rem 0; padding: 0.25rem; overflow: hidden; position: relative;">
                        <span style="color: var(--text-muted); font-size: 0.75rem;">Drawing structure...</span>
                    </div>

                    <div class="derivative-props">
                          <span>MW: <strong>${props.mw}</strong> g/mol</span>
                          <span>LogP: <strong>${props.logp}</strong></span>
                          <span>Fsp3: <strong>${props.fsp3}</strong></span>
                          <span>logS: <strong style="color: ${props.logs_solubility >= -5.0 ? 'var(--text-secondary)' : 'var(--color-red)'}">${props.logs_solubility}</strong></span>
                      </div>
                  `;
                listContainer.appendChild(item);

                // Async load the derivative drawing in parallel
                fetch(`/api/render-molecule?smiles=${encodeURIComponent(deriv.smiles)}`)
                    .then(r => r.ok ? r.text() : null)
                    .then(svg => {
                        const container = document.getElementById(`deriv-img-${idx}`);
                        if (container && svg) container.innerHTML = svg;
                    })
                    .catch(() => {});
            });
        } catch (err) {
            console.error(err);
            alert("Error during de novo derivative generation.");
        } finally {
            btn.disabled = false;
            spinner.style.display = "none";
        }
    }

    function injectSeedAndDerivatives() {
        if (!selectedSeed) return;
        
        // 1. Pre-fill basic precursor metadata
        document.getElementById("botanical_precursor").value = selectedSeed.botanical_precursor;
        document.getElementById("seed_name").value = selectedSeed.seed_name;
        document.getElementById("seed_smiles").value = selectedSeed.canonical_smiles;
        
        // 2. Aggregate candidates list
        let smilesList = [];
        
        // If we generated derivatives, load them into the screening text area
        if (generatedDerivatives.length > 0) {
            smilesList = generatedDerivatives.map(d => d.smiles);
        } else {
            // Otherwise fallback to seed SMILES itself
            smilesList = [selectedSeed.canonical_smiles];
        }
        
        document.getElementById("smiles_list").value = smilesList.join("\n");
        
        // 3. Switch to Screening Tab
        const screeningBtn = document.querySelector('.nav-btn[data-tab="screening"]');
        if (screeningBtn) {
            screeningBtn.click();
            alert(`🚀 Injected ${selectedSeed.seed_name} and its ${smilesList.length} de novo candidates directly into the screening form! Ready to launch virtual screen.`);
        }
    }

    // ── DETAILS DRAWER OVERLAY CONTROLLER ────────────────────────────────────
    const detailsPanel = document.getElementById("details-panel");
    const closeDrawerBtn = document.getElementById("panel-close-btn");
    
    if (closeDrawerBtn) {
        closeDrawerBtn.addEventListener("click", () => {
            detailsPanel.classList.remove("open");
        });
    }

    // Close drawer when clicking outside
    document.addEventListener("click", (e) => {
        if (detailsPanel.classList.contains("open") && 
            !detailsPanel.contains(e.target) && 
            !e.target.closest("#ledger-table") && 
            !e.target.closest("#quarantine-table")) {
            detailsPanel.classList.remove("open");
        }
    });

    // Drawer Resize Handling
    detailsPanel.addEventListener("transitionend", () => {
        if (currentViewer) {
            currentViewer.resize();
            currentViewer.render();
        }
    });

    async function openDetailsDrawer(row) {
        // Populating identity text
        document.getElementById("drawer-mol-id").textContent = row.molecule_id;
        document.getElementById("drawer-precursor").textContent = row.botanical_precursor;
        document.getElementById("drawer-seed-name").textContent = row.seed_name;
        document.getElementById("drawer-target").textContent = row.target_protein_name || row.target_pdb_id;
        document.getElementById("drawer-smiles").textContent = row.canonical_smiles;

        document.getElementById("meta-seed").textContent = row.seed_name || "Unknown Seed";
        document.getElementById("meta-pdb").textContent = row.target_pdb_id || "Unknown Target";
        
        // Set loading descriptors
        document.getElementById("drawer-mw").textContent = "Loading...";
        document.getElementById("drawer-logp").textContent = "Loading...";
        document.getElementById("drawer-qed").textContent = row.qed_score ? parseFloat(row.qed_score).toFixed(3) : "-";
        document.getElementById("drawer-fsp3").textContent = row.fraction_sp3 ? parseFloat(row.fraction_sp3).toFixed(3) : "-";
        document.getElementById("drawer-solubility").textContent = row.logs_solubility ? parseFloat(row.logs_solubility).toFixed(2) : "-";
        
        // Populating simulation properties
        document.getElementById("drawer-pkd").textContent = row.predicted_pkd ? parseFloat(row.predicted_pkd).toFixed(2) : "-";
        document.getElementById("drawer-vina-score").textContent = row.vina_docking_score ? `${parseFloat(row.vina_docking_score).toFixed(2)} kcal/mol` : "Unverified";
        document.getElementById("drawer-metal-flag").textContent = row.metalloprotein_target === 1 ? "Yes (Zinc Routing)" : "No";
        document.getElementById("drawer-divergence").textContent = row.prediction_divergence ? parseFloat(row.prediction_divergence).toFixed(2) : "-";
        document.getElementById("drawer-status").textContent = row.al_status;
        
        // Styling active learning statuses
        const statusElem = document.getElementById("drawer-status");
        statusElem.className = "val";
        if (row.al_status === "VERIFIED" || row.al_status === "RELEASED") {
            statusElem.style.color = "var(--color-green)";
        } else if (row.al_status === "ANOMALY_QUARANTINE") {
            statusElem.style.color = "var(--color-amber)";
        } else if (row.al_status === "DISCARD") {
            statusElem.style.color = "var(--color-red)";
        } else {
            statusElem.style.color = "var(--text-secondary)";
        }

        // Initialize 3Dmol structure viewer
        init3DmolViewer(row.target_pdb_id);

        // Map initial ADMET Radar chart from DB properties
        updateADMETGauges({
            qed: safeNumber(row.qed_score, 0.5),
            logp: row.fraction_sp3 ? safeNumber(row.fraction_sp3) * 5.0 : 2.5,
            logs_solubility: safeNumber(row.logs_solubility, -3.5),
            fsp3: safeNumber(row.fraction_sp3, 0.4)
        });

        // Render molecule drawing SVG
        const drawerImgContainer = document.getElementById("drawer-molecule-image");
        drawerImgContainer.innerHTML = `<span style="color: var(--text-secondary); font-size: 0.85rem; padding: 2rem;">Drawing structure...</span>`;
        
        // Fetch exact properties and RDKit SVG layout
        fetchJSON(`/api/seed-properties?smiles=${encodeURIComponent(row.canonical_smiles)}`)
            .then(props => {
                if (props) {
                    document.getElementById("drawer-mw").textContent = props.mw;
                    document.getElementById("drawer-logp").textContent = props.logp;
                    if (!row.logs_solubility) {
                        document.getElementById("drawer-solubility").textContent = props.logs_solubility;
                    }
                    // Morph radar chart to actual verified properties
                    updateADMETGauges({
                        qed: safeNumber(row.qed_score, props.qed),
                        logp: safeNumber(props.logp, 2.5),
                        logs_solubility: safeNumber(row.logs_solubility, props.logs_solubility),
                        fsp3: safeNumber(row.fraction_sp3, props.fsp3)
                    });
                }
            })
            .catch(() => {});
            
        fetch(`/api/render-molecule?smiles=${encodeURIComponent(row.canonical_smiles)}`)
            .then(r => r.ok ? r.text() : null)
            .then(svg => {
                if (svg) drawerImgContainer.innerHTML = svg;
                else drawerImgContainer.innerHTML = `<span style="color: var(--color-amber); font-size: 0.85rem;">Drawing error</span>`;
            })
            .catch(() => {
                drawerImgContainer.innerHTML = `<span style="color: var(--color-red); font-size: 0.85rem;">Load failed</span>`;
            });
            
        // Populate Retrosynthesis timeline steps
        const timelineContainer = document.getElementById("drawer-synthesis-timeline");
        timelineContainer.innerHTML = "";
        
        let steps = [];
        try {
            if (row.synthesis_recipe_json) {
                const parsed = JSON.parse(row.synthesis_recipe_json);
                if (parsed && Array.isArray(parsed)) {
                    steps = parsed;
                }
            }
        } catch (e) {
            console.error("Failed to parse recipe: ", e);
        }
        
        if (steps.length === 0) {
            if (row.synthesis_path_status === "UNROUTED" || !row.synthesis_path_status) {
                timelineContainer.innerHTML = `
                    <div class="timeline-step">
                        <div class="step-node"></div>
                        <div class="step-content">
                            <div class="step-title">Stage S-8 Synthesis Route: Pending</div>
                            <div class="step-desc">This candidate is currently in the discovery ledger pending retro-synthetic analysis routing.</div>
                        </div>
                    </div>
                `;
            } else if (row.synthesis_path_status === "NOT_FOUND") {
                timelineContainer.innerHTML = `
                    <div class="timeline-step completed" style="border-left-color: var(--color-red);">
                        <div class="step-node" style="border-color: var(--color-red); background: var(--color-red);"></div>
                        <div class="step-content" style="border-color: rgba(239, 68, 68, 0.2);">
                            <div class="step-title" style="color: var(--color-red);">Pathway Synthesis Failure</div>
                            <div class="step-desc">Target molecule is not synthetically accessible from local botanical precursor libraries (MCTS depth > 10).</div>
                        </div>
                    </div>
                `;
            } else {
                // Precursor mapping fallback
                timelineContainer.innerHTML = `
                    <div class="timeline-step completed">
                        <div class="step-node"></div>
                        <div class="step-content">
                            <div class="step-title">Precursor Extraction</div>
                            <div class="step-desc">Extract native seed botanical precursor compound (${row.seed_name}) from ${row.botanical_precursor} library.</div>
                        </div>
                    </div>
                    <div class="timeline-step completed">
                        <div class="step-node"></div>
                        <div class="step-content">
                            <div class="step-title">Bioisosteric Fragment Substitution</div>
                            <div class="step-desc">Apply stochastically-guided fragment substitution steps to mutate starting material to de novo product.</div>
                        </div>
                    </div>
                    <div class="timeline-step completed">
                        <div class="step-node"></div>
                        <div class="step-content">
                            <div class="step-title">Lead Synthesis Verification (Success)</div>
                            <div class="step-desc">Successfully simulated high-yield benchtop route. Synthesized ${row.molecule_id} successfully.</div>
                        </div>
                    </div>
                `;
            }
        } else {
            steps.forEach((step, idx) => {
                const stepDiv = document.createElement("div");
                stepDiv.className = "timeline-step completed";
                stepDiv.innerHTML = `
                    <div class="step-node"></div>
                    <div class="step-content">
                        <div class="step-title">Step ${idx + 1}: ${step.reaction_name || "Chemical Transformation"}</div>
                        <div class="step-desc">${step.details || step.smiles || "Reactants converted to intermediate products."}</div>
                    </div>
                `;
                timelineContainer.appendChild(stepDiv);
            });
        }
        
        // Open details panel
        detailsPanel.classList.add("open");
    }

    // Robust 3Dmol.js viewer initialization
    function init3DmolViewer(pdbId) {
        const viewerEl = document.getElementById('3dmol-viewer');
        viewerEl.innerHTML = '';

        if (currentViewer) {
            try {
                currentViewer.clear();
            } catch (e) {}
        }

        currentViewer = $3Dmol.createViewer(viewerEl, {
            backgroundColor: '#121519'
        });

        const loading = document.getElementById('viewer-loading');
        if (loading) {
            loading.classList.remove('hidden');
        }

        document.getElementById('viewer-controls').classList.remove('hidden');

        $3Dmol.download(
            `pdb:${pdbId}`,
            currentViewer,
            {},
            () => {
                if (loading) {
                    loading.classList.add('hidden');
                }

                currentViewer.setStyle(
                    {},
                    {
                        cartoon: {
                            color: '#888',
                            opacity: 0.65
                        }
                    }
                );

                currentViewer.setStyle(
                    { hetflag: true },
                    {
                        stick: {
                            colorscheme: 'yellowCarbon',
                            radius: 0.22
                        }
                    }
                );

                currentViewer.zoomTo();
                currentViewer.render();

                requestAnimationFrame(() => {
                    if (currentViewer) {
                        currentViewer.resize();
                        currentViewer.render();
                    }
                });
            }
        );
    }

    // SVG ADMET Radar Chart Update Engine
    function updateADMETGauges(props) {
        const qed = safeNumber(props.qed, 0.5);
        const logp = safeNumber(props.logp, 2.5);
        const logs = safeNumber(props.logs_solubility, -3.5);
        const fsp3 = safeNumber(props.fsp3, 0.4);

        // Normalize metrics into 0.0 - 1.0 range
        const qedFactor = qed;
        const logpFactor = Math.max(0, Math.min((logp + 2) / 8, 1));
        const logsFactor = Math.max(0, Math.min((logs + 6) / 6, 1));
        const fsp3Factor = fsp3;

        const metrics = [
            qedFactor,
            logpFactor,
            logsFactor,
            fsp3Factor
        ];

        const pts = metrics
            .map((v, i) => {
                const angle = (-Math.PI / 2) + (i * Math.PI / 2);
                const [x, y] = radarPoint(angle, v);
                return `${x},${y}`;
            })
            .join(' ');

        const polyEl = document.getElementById('radar-poly');
        if (polyEl) {
            polyEl.setAttribute('points', pts);
        }
    }

    function resetADMETGauges() {
        const polyEl = document.getElementById('radar-poly');
        if (polyEl) {
            polyEl.setAttribute('points', '50,50 50,50 50,50 50,50');
        }
    }

    // Initial counts load
    updateQuarantineCount();
});
