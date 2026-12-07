// EthnoGen Research Workbench client
document.addEventListener("DOMContentLoaded", () => {
    const state = { step: "study", mode: "simple", seeds: [], selectedSeed: null, seedPage: 0, seedPageSize: 24, targets: [], currentRun: null, pendingReview: null, poller: null };
    const $ = (id) => document.getElementById(id);
    const esc = (value) => String(value ?? "").replace(/[&<>\"]/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));

    async function api(path, options) {
        const response = await fetch(path, options);
        const data = await (((response.headers.get("content-type") || "").includes("application/json")) ? response.json() : response.text());
        if (!response.ok) throw new Error(data?.detail || data?.message || `Request failed (${response.status})`);
        return data;
    }

    function showNotice(message, kind = "success") {
        const notice = $("notice");
        notice.textContent = message;
        notice.className = `notice ${kind}`;
        notice.hidden = false;
        if (kind === "success") setTimeout(() => { notice.hidden = true; }, 5000);
    }

    function goTo(step) {
        state.step = step;
        document.querySelectorAll(".workflow-step").forEach((panel) => panel.classList.toggle("active", panel.id === `step-${step}`));
        document.querySelectorAll(".step-btn").forEach((button) => button.classList.toggle("active", button.dataset.step === step));
        if (step === "results") loadResults();
        if (step === "review") loadReview();
        if (step === "run") updateRunSummary();
    }

    function updateStudyLabel() { $("current-study-label").textContent = $("study-name").value.trim() || "Untitled study"; }

    function setMode(expert) {
        state.mode = expert ? "expert" : "simple";
        document.body.classList.toggle("expert-mode", expert);
        $("mode-label").textContent = expert ? "Expert mode" : "Simple mode";
    }

    async function loadSeeds() {
        try {
            const data = await api("/api/ayur-seeds");
            state.seeds = data.results || [];
            $("seed-count").textContent = `${state.seeds.length} verified seeds`;
            renderSeeds();
            if (!state.selectedSeed && state.seeds[0]) selectSeed(state.seeds[0]);
        } catch (error) { $("seed-count").textContent = "Library unavailable"; showNotice(error.message, "error"); }
    }

    function renderSeeds() {
        const query = $("seed-search").value.trim().toLowerCase();
        const matches = state.seeds.filter((seed) => `${seed.seed_name} ${seed.botanical_precursor}`.toLowerCase().includes(query));
        const pageCount = Math.max(1, Math.ceil(matches.length / state.seedPageSize));
        state.seedPage = Math.min(state.seedPage, pageCount - 1);
        const start = state.seedPage * state.seedPageSize;
        const pageMatches = matches.slice(start, start + state.seedPageSize);
        $("seed-results").innerHTML = pageMatches.map((seed) => `<button class="seed-card ${state.selectedSeed?.seed_name === seed.seed_name ? "selected" : ""}" data-seed="${esc(seed.seed_name)}"><strong>${esc(seed.seed_name)}</strong><small>${esc(seed.botanical_precursor)}</small></button>`).join("") || `<div class="empty-cell">No seeds match this search.</div>`;
        $("seed-results").querySelectorAll("[data-seed]").forEach((button) => button.addEventListener("click", () => selectSeed(state.seeds.find((seed) => seed.seed_name === button.dataset.seed))));
        $("seed-page").textContent = `Page ${state.seedPage + 1} of ${pageCount} · ${matches.length} matches`;
        $("seed-prev").disabled = state.seedPage === 0;
        $("seed-next").disabled = state.seedPage >= pageCount - 1;
    }

    function selectSeed(seed) {
        if (!seed) return;
        state.selectedSeed = seed;
        $("selected-seed").hidden = false;
        $("selected-seed").innerHTML = `<b>${esc(seed.seed_name)}</b> · ${esc(seed.botanical_precursor)} <span class="muted">Selected starting material</span>`;
        $("botanical_precursor").value = seed.botanical_precursor || "";
        $("seed_name").value = seed.seed_name || "";
        $("seed_smiles").value = seed.canonical_smiles || "";
        $("plan-seed").textContent = seed.seed_name || "Selected seed";
        renderSeeds();
    }

    async function loadTargets() {
        try {
            const data = await api("/api/targets");
            state.targets = data.results || [];
        } catch (_) {
            state.targets = ["6LU7", "5KIR", "1HSG", "4EY7", "5I6X", "5IRZ", "6E3Y", "6X3S"].map((pdb_id) => ({ pdb_id, name: `Local target ${pdb_id}`, available: true }));
        }
        $("target-select").innerHTML = state.targets.map((target) => `<option value="${esc(target.pdb_id)}">${esc(target.pdb_id)} — ${esc(target.name)}</option>`).join("");
        updateTarget();
    }

    function updateTarget() {
        const target = state.targets.find((item) => item.pdb_id === $("target-select").value) || state.targets[0];
        if (!target) return;
        $("target-title").textContent = target.name;
        $("target-description").textContent = "Validated local protein structure available to the screening engine.";
        $("target-pdb-label").textContent = target.pdb_id;
        $("plan-target").textContent = target.pdb_id;
        $("target-availability").textContent = target.available ? "LOCAL STRUCTURE AVAILABLE" : "CHECK TARGET FILE";
    }

    function payloadForRun() {
        const target = state.targets.find((item) => item.pdb_id === $("target-select").value) || {};
        const seed = state.selectedSeed || {};
        const customSmiles = $("smiles_list").value.split("\n").map((line) => line.trim()).filter(Boolean);
        return { study_name: $("study-name").value.trim() || "Untitled research run", hypothesis: $("hypothesis").value.trim(), botanical_precursor: $("botanical_precursor").value.trim(), seed_name: $("seed_name").value.trim(), seed_smiles: $("seed_smiles").value.trim() || seed.canonical_smiles, target_pdb_id: target.pdb_id || "6LU7", target_protein_name: target.name || target.pdb_id || "Local target", candidate_source: customSmiles.length ? "expert_smiles_override" : "seed_library", smiles_list: customSmiles, metalloprotein_flag: $("metalloprotein_flag").checked, is_cns_target: $("is_cns_target").checked, mode: state.mode };
    }

    function updateRunSummary() {
        const payload = payloadForRun();
        $("run-summary-title").textContent = payload.study_name;
        $("run-summary-text").textContent = `${payload.seed_name || "Selected seed"} against ${payload.target_pdb_id || "selected target"}. ${payload.hypothesis || "No hypothesis note added."}`;
    }

    async function launchRun() {
        const payload = payloadForRun();
        if (!payload.seed_smiles || !payload.target_pdb_id) return showNotice("Choose a seed and target before launching the run.", "error");
        $("launch-run-btn").disabled = true;
        try {
            const data = await api("/api/runs", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
            state.currentRun = { run_id: data.run_id, status: "QUEUED" };
            $("run-ready").hidden = true; $("run-monitor").hidden = false;
            $("monitor-run-id").textContent = data.run_id;
            $("top-run-status").textContent = "Queued";
            pollRun();
        } catch (error) { showNotice(error.message, "error"); $("launch-run-btn").disabled = false; }
    }

    async function pollRun() {
        if (!state.currentRun) return;
        try {
            const run = await api(`/api/runs/${encodeURIComponent(state.currentRun.run_id)}`);
            state.currentRun = run;
            const total = Number(run.total_candidates || 0), processed = Number(run.processed_candidates || 0);
            const percent = total ? Math.min(100, Math.round((processed / total) * 100)) : (run.status === "COMPLETED" ? 100 : 8);
            $("monitor-status").textContent = run.status;
            $("monitor-stage").textContent = run.current_stage || "Queued for screening";
            $("monitor-count").textContent = `${processed} / ${total || "—"}`;
            $("monitor-accepted").textContent = run.accepted_count || 0;
            $("monitor-quarantine").textContent = run.quarantine_count || 0;
            $("run-progress-bar").style.width = `${percent}%`;
            $("run-progress-percent").textContent = `${percent}%`;
            const stage = String(run.current_stage || "").toLowerCase();
            document.querySelectorAll("[data-run-stage]").forEach((marker) => {
                const markerStage = marker.dataset.runStage.toLowerCase();
                const active = (markerStage === "s-0" && (stage.includes("prepar") || stage.includes("generat") || stage.includes("target"))) ||
                    (markerStage === "s-1" && (stage.includes("safety") || stage.includes("filter") || stage.includes("screen"))) ||
                    (markerStage === "s-5" && (stage.includes("model") || stage.includes("dock") || stage.includes("affinity"))) ||
                    (markerStage === "s-8" && stage.includes("synth"));
                marker.classList.toggle("active", active || run.status === "COMPLETED");
            });
            $("top-run-status").textContent = run.status;
            $("monitor-error").hidden = !run.error_message; $("monitor-error").textContent = run.error_message || "";
            if (["COMPLETED", "FAILED"].includes(run.status)) { if (state.poller) clearTimeout(state.poller); $("launch-run-btn").disabled = false; if (run.status === "COMPLETED") showNotice("Run complete. Results are ready to inspect."); }
            else state.poller = setTimeout(pollRun, 2500);
        } catch (error) { showNotice(error.message, "error"); }
    }

    function statusBadge(status) { const cls = status === "VERIFIED" || status === "RELEASED" ? "verified" : status === "ANOMALY_QUARANTINE" ? "quarantine" : status === "DISCARD" ? "rejected" : ""; return `<span class="status-badge ${cls}">${esc(status || "PENDING")}</span>`; }

    async function loadResults() {
        const body = $("ledger-table").querySelector("tbody"); body.innerHTML = `<tr><td colspan="8" class="empty-cell">Loading results…</td></tr>`;
        try {
            const data = await api(state.currentRun?.run_id ? `/api/runs/${encodeURIComponent(state.currentRun.run_id)}/results` : "/api/ledger");
            const rows = data.results || []; const verified = rows.filter((row) => ["VERIFIED", "RELEASED"].includes(row.al_status));
            $("stat-total-leads").textContent = rows.length; $("stat-verified-leads").textContent = verified.length; $("quarantine-count").textContent = rows.filter((row) => row.al_status === "ANOMALY_QUARANTINE").length; $("results-heading").textContent = state.currentRun?.run_id || "Existing ledger";
            body.innerHTML = rows.length ? rows.map((row, index) => `<tr data-result-index="${index}"><td><b>${esc(row.molecule_id)}</b></td><td>${esc(row.seed_name)}</td><td>${esc(row.target_pdb_id)}</td><td>${row.qed_score == null ? "—" : Number(row.qed_score).toFixed(3)}</td><td>${row.predicted_pkd == null ? "—" : Number(row.predicted_pkd).toFixed(2)}</td><td>${row.vina_docking_score == null ? "—" : Number(row.vina_docking_score).toFixed(2)}</td><td>${esc(row.synthesis_path_status || "UNROUTED")}</td><td>${statusBadge(row.al_status)}</td></tr>`).join("") : `<tr><td colspan="8" class="empty-cell">No completed candidates for this run yet.</td></tr>`;
            body.querySelectorAll("[data-result-index]").forEach((row, index) => row.addEventListener("click", () => openDetails(rows[index])));
            state.resultRows = rows;
            if (document.body.classList.contains("expert-mode")) loadSynergy();
        } catch (error) { body.innerHTML = `<tr><td colspan="8" class="empty-cell">${esc(error.message)}</td></tr>`; }
    }

    async function loadReview() {
        const body = $("quarantine-table").querySelector("tbody"); body.innerHTML = `<tr><td colspan="5" class="empty-cell">Loading review queue…</td></tr>`;
        try {
            const data = await api(state.currentRun?.run_id ? `/api/runs/${encodeURIComponent(state.currentRun.run_id)}/results` : "/api/quarantine");
            const rows = (data.results || []).filter((row) => row.al_status === "ANOMALY_QUARANTINE");
            $("review-count-label").textContent = `${rows.length} unresolved`;
            body.innerHTML = rows.length ? rows.map((row, index) => `<tr><td><b>${esc(row.molecule_id)}</b></td><td>${Number(row.predicted_pkd || 0).toFixed(2)}</td><td>${row.vina_docking_score == null ? "—" : (-Number(row.vina_docking_score) / 1.3633).toFixed(2)}</td><td><b>${Number(row.prediction_divergence || 0).toFixed(2)}</b></td><td><button class="outline-btn review-action" data-review="${index}:RELEASE">Release</button> <button class="outline-btn review-action" data-review="${index}:DISCARD">Discard</button></td></tr>`).join("") : `<tr><td colspan="5" class="empty-cell">No anomalies require a decision.</td></tr>`;
            state.reviewRows = rows;
            body.querySelectorAll(".review-action").forEach((button) => button.addEventListener("click", (event) => { const [index, action] = event.currentTarget.dataset.review.split(":"); openReviewDialog(rows[Number(index)], action); }));
        } catch (error) { body.innerHTML = `<tr><td colspan="5" class="empty-cell">${esc(error.message)}</td></tr>`; }
    }

    async function loadSynergy() {
        try { const data = await api("/api/synergy"); const body = $("synergy-table").querySelector("tbody"); body.innerHTML = (data.results || []).slice(0, 30).map((row) => `<tr><td>${esc(row.active_lead_id)}</td><td>${esc(row.adjuvant_name)}</td><td>${Number(row.xgboost_shield_prob || 0).toFixed(2)}</td><td>${Number(row.synergy_score || 0).toFixed(2)}</td></tr>`).join("") || `<tr><td colspan="4" class="empty-cell">No synergy pairs computed yet.</td></tr>`; } catch (_) {}
    }

    function openReviewDialog(row, action) { state.pendingReview = { row, action }; $("dialog-title").textContent = action === "RELEASE" ? "Release this candidate?" : "Discard this candidate?"; $("dialog-copy").textContent = `${row.molecule_id} has a prediction divergence of ${Number(row.prediction_divergence || 0).toFixed(2)}. Confirming will update the local ledger.`; $("dialog-rationale").value = ""; $("review-dialog").hidden = false; }
    async function confirmReview() { if (!state.pendingReview) return; const { row, action } = state.pendingReview; $("dialog-confirm").disabled = true; try { await api("/api/quarantine/action", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ molecule_id: row.molecule_id, action, run_id: state.currentRun?.run_id || null, rationale: $("dialog-rationale").value.trim() }) }); $("review-dialog").hidden = true; showNotice(`${row.molecule_id} marked ${action === "RELEASE" ? "released" : "discarded"}.`); loadReview(); loadResults(); } catch (error) { showNotice(error.message, "error"); } finally { $("dialog-confirm").disabled = false; } }

    async function openDetails(row) { $("drawer-mol-id").textContent = row.molecule_id; $("drawer-precursor").textContent = row.botanical_precursor || "—"; $("drawer-seed-name").textContent = row.seed_name || "—"; $("drawer-target").textContent = row.target_protein_name || row.target_pdb_id || "—"; $("drawer-smiles").textContent = row.canonical_smiles || "—"; $("drawer-qed").textContent = row.qed_score == null ? "—" : Number(row.qed_score).toFixed(3); $("drawer-fsp3").textContent = row.fraction_sp3 == null ? "—" : Number(row.fraction_sp3).toFixed(3); $("drawer-solubility").textContent = row.logs_solubility == null ? "—" : Number(row.logs_solubility).toFixed(2); $("drawer-pkd").textContent = row.predicted_pkd == null ? "—" : Number(row.predicted_pkd).toFixed(2); $("drawer-vina-score").textContent = row.vina_docking_score == null ? "Unverified" : `${Number(row.vina_docking_score).toFixed(2)} kcal/mol`; $("drawer-metal-flag").textContent = row.metalloprotein_target ? "Yes" : "No"; $("drawer-divergence").textContent = row.prediction_divergence == null ? "—" : Number(row.prediction_divergence).toFixed(2); $("drawer-status").textContent = row.al_status || "—"; $("drawer-mw").textContent = "Loading…"; $("drawer-logp").textContent = "Loading…"; $("drawer-molecule-image").textContent = "Drawing structure…"; $("details-drawer").classList.add("active");
        try { const props = await api(`/api/seed-properties?smiles=${encodeURIComponent(row.canonical_smiles)}`); $("drawer-mw").textContent = props.mw; $("drawer-logp").textContent = props.logp; } catch (_) {}
        try { const svg = await api(`/api/render-molecule?smiles=${encodeURIComponent(row.canonical_smiles)}`); $("drawer-molecule-image").innerHTML = svg; } catch (_) { $("drawer-molecule-image").textContent = "Structure unavailable"; }
        $("drawer-synthesis-timeline").textContent = row.synthesis_path_status ? `${row.synthesis_path_status}${row.synthesis_steps ? ` · ${row.synthesis_steps} steps` : ""}` : "Synthesis route not recorded.";
    }

    document.querySelectorAll("[data-next]").forEach((button) => button.addEventListener("click", () => { updateStudyLabel(); if (button.dataset.next === "run") updateRunSummary(); goTo(button.dataset.next); }));
    document.querySelectorAll("[data-back]").forEach((button) => button.addEventListener("click", () => goTo(button.dataset.back)));
    document.querySelectorAll(".step-btn").forEach((button) => button.addEventListener("click", () => goTo(button.dataset.step)));
    $("expert-mode-toggle").addEventListener("change", (event) => { setMode(event.target.checked); if (event.target.checked && state.step === "results") loadSynergy(); });
    $("study-name").addEventListener("input", updateStudyLabel); $("seed-search").addEventListener("input", () => { state.seedPage = 0; renderSeeds(); }); $("seed-prev").addEventListener("click", () => { state.seedPage -= 1; renderSeeds(); }); $("seed-next").addEventListener("click", () => { state.seedPage += 1; renderSeeds(); }); $("target-select").addEventListener("change", updateTarget); $("launch-run-btn").addEventListener("click", launchRun); $("refresh-ledger-btn").addEventListener("click", loadResults); $("close-drawer-btn").addEventListener("click", () => $("details-drawer").classList.remove("active")); $("dialog-cancel").addEventListener("click", () => $("review-dialog").hidden = true); $("dialog-confirm").addEventListener("click", confirmReview);
    $("history-btn").addEventListener("click", async () => { try { const data = await api("/api/runs"); const latest = (data.results || []).slice(0, 3).map((run) => `${run.study_name} — ${run.status}`).join(" · "); showNotice(latest || "No saved runs yet."); } catch (error) { showNotice(error.message, "error"); } });
    document.addEventListener("click", (event) => { if ($("details-drawer").classList.contains("active") && !$("details-drawer").contains(event.target) && !event.target.closest("#ledger-table")) $("details-drawer").classList.remove("active"); });
    updateStudyLabel(); setMode(false); loadSeeds(); loadTargets();
});
