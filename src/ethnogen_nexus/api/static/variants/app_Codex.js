// Guided research interface. Expert mode stays on the current dashboard.
document.addEventListener("DOMContentLoaded", () => {
    const state = {
        phase: "study",
        seeds: [],
        selectedSeed: null,
        seedPage: 0,
        seedPageSize: 24,
        targets: [],
        currentRun: null,
        poller: null,
        resultRows: []
    };
    const $ = (id) => document.getElementById(id);
    const esc = (value) => String(value ?? "").replace(/[&<>\"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
    const phaseNames = { study: "Study", seed: "Seeds", prepare: "Prepare", run: "Run", results: "Results", review: "Review" };

    async function api(path, options) {
        const response = await fetch(path, options);
        const data = await (((response.headers.get("content-type") || "").includes("application/json")) ? response.json() : response.text());
        if (!response.ok) throw new Error(data?.detail || data?.message || `Request failed (${response.status})`);
        return data;
    }

    function notice(message, kind = "success") {
        const el = $("guided-notice");
        el.textContent = message;
        el.className = `guided-notice ${kind}`;
        el.hidden = false;
        clearTimeout(notice.timer);
        notice.timer = setTimeout(() => { el.hidden = true; }, 4500);
    }

    function activatePhase(phase) {
        state.phase = phase;
        document.querySelectorAll(".guided-phase").forEach((panel) => panel.classList.toggle("active", panel.dataset.phase === phase));
        const order = ["study", "seed", "prepare", "run", "results", "review"];
        const index = order.indexOf(phase);
        $("guided-progress-label").textContent = `${String(index + 1).padStart(2, "0")} / 06 · ${phaseNames[phase]}`;
        $("guided-progress-bar").style.width = `${((index + 1) / order.length) * 100}%`;
        if (phase === "prepare") updatePrepare();
        if (phase === "run") updateRunSummary();
        if (phase === "results") loadGuidedResults();
        if (phase === "review") loadGuidedReview();
        window.scrollTo({ top: 0, behavior: "smooth" });
    }

    function showMode(mode) {
        $("codex-welcome").hidden = true;
        $("codex-guided").hidden = mode !== "guided";
        $("codex-expert").hidden = mode !== "expert";
        if (mode === "guided") activatePhase(state.phase || "study");
        if (mode === "expert") window.setTimeout(syncExpertFrame, 120);
    }

    function selectSeed(seed) {
        if (!seed) return;
        state.selectedSeed = seed;
        $("guided-selected-seed").hidden = false;
        $("guided-selected-seed").innerHTML = `<b>${esc(seed.seed_name)}</b> · ${esc(seed.botanical_precursor)} <span>Selected starting material</span>`;
        $("guided-plan-seed").textContent = seed.seed_name || "Selected seed";
        renderSeeds();
    }

    function renderSeeds() {
        const query = $("guided-seed-search").value.trim().toLowerCase();
        const matches = state.seeds.filter((seed) => `${seed.seed_name} ${seed.botanical_precursor}`.toLowerCase().includes(query));
        const pages = Math.max(1, Math.ceil(matches.length / state.seedPageSize));
        state.seedPage = Math.min(state.seedPage, pages - 1);
        const visible = matches.slice(state.seedPage * state.seedPageSize, (state.seedPage + 1) * state.seedPageSize);
        $("guided-seed-results").innerHTML = visible.map((seed) => `<button class="guided-seed-card ${state.selectedSeed?.seed_name === seed.seed_name ? "selected" : ""}" data-seed="${esc(seed.seed_name)}"><strong>${esc(seed.seed_name)}</strong><small>${esc(seed.botanical_precursor)}</small></button>`).join("") || `<p class="empty-guided">No verified seeds match this search.</p>`;
        $("guided-seed-results").querySelectorAll("[data-seed]").forEach((button) => button.addEventListener("click", () => selectSeed(state.seeds.find((seed) => seed.seed_name === button.dataset.seed))));
        $("guided-seed-page").textContent = `Page ${state.seedPage + 1} of ${pages} · ${matches.length} matches`;
        $("guided-seed-prev").disabled = state.seedPage === 0;
        $("guided-seed-next").disabled = state.seedPage >= pages - 1;
    }

    async function loadSeeds() {
        try {
            const data = await api("/api/ayur-seeds");
            state.seeds = data.results || [];
            $("guided-seed-count").textContent = `${state.seeds.length} verified seeds`;
            if (!state.selectedSeed && state.seeds[0]) selectSeed(state.seeds[0]);
            else renderSeeds();
        } catch (error) {
            $("guided-seed-count").textContent = "Library unavailable";
            notice(error.message, "error");
        }
    }

    async function loadTargets() {
        try {
            const data = await api("/api/targets");
            state.targets = data.results || [];
        } catch (_) {
            state.targets = ["6LU7", "5KIR", "1HSG", "4EY7", "5I6X", "5IRZ", "6E3Y", "6X3S"].map((pdb_id) => ({ pdb_id, name: `Local target ${pdb_id}`, available: true }));
        }
        $("guided-target-select").innerHTML = state.targets.map((target) => `<option value="${esc(target.pdb_id)}">${esc(target.pdb_id)} — ${esc(target.name)}</option>`).join("");
        updateTarget();
    }

    function updateTarget() {
        const target = state.targets.find((item) => item.pdb_id === $("guided-target-select").value) || state.targets[0];
        if (!target) return;
        $("guided-target-title").textContent = target.name;
        $("guided-target-description").textContent = "Validated local protein structure available to the screening engine.";
        $("guided-target-pdb").textContent = target.pdb_id;
    }

    function updatePrepare() {
        $("guided-plan-seed").textContent = state.selectedSeed?.seed_name || "Choose a seed";
    }

    function guidedPayload() {
        const target = state.targets.find((item) => item.pdb_id === $("guided-target-select").value) || state.targets[0] || {};
        const seed = state.selectedSeed || {};
        return {
            study_name: $("guided-study-name").value.trim() || "Untitled research run",
            hypothesis: $("guided-hypothesis").value.trim(),
            botanical_precursor: seed.botanical_precursor || "",
            seed_name: seed.seed_name || "",
            seed_smiles: seed.canonical_smiles || "",
            target_pdb_id: target.pdb_id || "6LU7",
            target_protein_name: target.name || target.pdb_id || "Local target",
            candidate_source: "seed_library",
            smiles_list: [],
            metalloprotein_flag: $("guided-metalloprotein").checked,
            is_cns_target: $("guided-cns").checked,
            mode: "guided"
        };
    }

    function updateRunSummary() {
        const payload = guidedPayload();
        $("guided-run-title").textContent = payload.study_name;
        $("guided-run-summary").textContent = `${payload.seed_name || "Selected seed"} against ${payload.target_pdb_id}. ${payload.hypothesis || "No hypothesis note added."}`;
    }

    function setRunStage(run) {
        const total = Number(run.total_candidates || 0);
        const processed = Number(run.processed_candidates || 0);
        const percent = total ? Math.min(100, Math.round((processed / total) * 100)) : (run.status === "COMPLETED" ? 100 : 8);
        $("guided-monitor-stage").textContent = run.current_stage || "Queued for screening";
        $("guided-progress-percent").textContent = `${percent}%`;
        $("guided-progress-fill").style.width = `${percent}%`;
        $("guided-monitor-count").textContent = `${processed} / ${total || "—"}`;
        $("guided-monitor-accepted").textContent = run.accepted_count || 0;
        $("guided-monitor-quarantine").textContent = run.quarantine_count || 0;
        const stage = String(run.current_stage || "").toLowerCase();
        document.querySelectorAll("[data-guided-stage]").forEach((marker) => {
            const markerStage = marker.dataset.guidedStage;
            const active = (markerStage === "s-0" && (stage.includes("prepar") || stage.includes("generat") || stage.includes("target"))) ||
                (markerStage === "s-1" && (stage.includes("safety") || stage.includes("filter") || stage.includes("screen"))) ||
                (markerStage === "s-5" && (stage.includes("model") || stage.includes("dock") || stage.includes("affinity"))) ||
                (markerStage === "s-8" && stage.includes("synth"));
            marker.classList.toggle("active", active || run.status === "COMPLETED");
        });
        $("guided-run-error").hidden = !run.error_message;
        $("guided-run-error").textContent = run.error_message || "";
    }

    async function pollRun() {
        if (!state.currentRun?.run_id) return;
        try {
            const run = await api(`/api/runs/${encodeURIComponent(state.currentRun.run_id)}`);
            state.currentRun = run;
            setRunStage(run);
            if (["COMPLETED", "FAILED"].includes(run.status)) {
                clearTimeout(state.poller);
                $("guided-launch-run").disabled = false;
                if (run.status === "COMPLETED") notice("Run complete. Results are ready to inspect.");
            } else state.poller = setTimeout(pollRun, 2500);
        } catch (error) { notice(error.message, "error"); }
    }

    async function launchRun() {
        const payload = guidedPayload();
        if (!payload.seed_smiles || !payload.target_pdb_id) return notice("Choose a seed and target before launching the run.", "error");
        $("guided-launch-run").disabled = true;
        try {
            const data = await api("/api/runs", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
            state.currentRun = { run_id: data.run_id, status: "QUEUED" };
            setRunStage({ ...state.currentRun, current_stage: "Queued for screening", total_candidates: 0 });
            pollRun();
        } catch (error) { notice(error.message, "error"); $("guided-launch-run").disabled = false; }
    }

    function statusBadge(status) {
        const label = status || "PENDING";
        return `<span class="table-status ${label === "VERIFIED" || label === "RELEASED" ? "good" : label === "ANOMALY_QUARANTINE" ? "warn" : ""}">${esc(label)}</span>`;
    }

    async function loadGuidedResults() {
        const body = $("guided-results-table").querySelector("tbody");
        body.innerHTML = `<tr><td colspan="6">Loading results…</td></tr>`;
        try {
            const data = await api(state.currentRun?.run_id ? `/api/runs/${encodeURIComponent(state.currentRun.run_id)}/results` : "/api/ledger");
            state.resultRows = data.results || [];
            const verified = state.resultRows.filter((row) => ["VERIFIED", "RELEASED"].includes(row.al_status));
            $("guided-total-leads").textContent = state.resultRows.length;
            $("guided-verified-leads").textContent = verified.length;
            $("guided-quarantine-count").textContent = state.resultRows.filter((row) => row.al_status === "ANOMALY_QUARANTINE").length;
            body.innerHTML = state.resultRows.length ? state.resultRows.map((row, index) => `<tr data-result-index="${index}"><td><b>${esc(row.molecule_id)}</b></td><td>${esc(row.seed_name)}</td><td>${esc(row.target_pdb_id)}</td><td>${row.qed_score == null ? "—" : Number(row.qed_score).toFixed(3)}</td><td>${row.predicted_pkd == null ? "—" : Number(row.predicted_pkd).toFixed(2)}</td><td>${statusBadge(row.al_status)}</td></tr>`).join("") : `<tr><td colspan="6">No completed candidates for this run yet.</td></tr>`;
        } catch (error) { body.innerHTML = `<tr><td colspan="6">${esc(error.message)}</td></tr>`; }
    }

    async function loadGuidedReview() {
        const list = $("guided-review-list");
        list.innerHTML = `<p class="empty-guided">Loading review queue…</p>`;
        try {
            let data = await api(state.currentRun?.run_id ? `/api/runs/${encodeURIComponent(state.currentRun.run_id)}/results` : "/api/quarantine");
            let rows = (data.results || []).filter((row) => row.al_status === "ANOMALY_QUARANTINE");
            if (state.currentRun?.run_id && !rows.length) {
                const fallback = await api("/api/quarantine");
                rows = (fallback.results || []).filter((row) => row.al_status === "ANOMALY_QUARANTINE");
            }
            $("guided-review-count").textContent = `${rows.length} unresolved`;
            list.innerHTML = rows.length ? rows.map((row, index) => `<div class="review-item"><div><strong>${esc(row.molecule_id)}</strong><span>Prediction divergence: ${Number(row.prediction_divergence || 0).toFixed(2)} · Predicted pKd: ${Number(row.predicted_pkd || 0).toFixed(2)} · Docking: ${row.vina_docking_score == null ? "—" : Number(row.vina_docking_score).toFixed(2)}</span></div><div class="review-item-actions"><button class="back-button" data-review-action="${index}:RELEASE">Release</button><button class="back-button" data-review-action="${index}:DISCARD">Discard</button></div></div>`).join("") : `<p class="empty-guided">No anomalies require a decision.</p>`;
            list.querySelectorAll("[data-review-action]").forEach((button) => button.addEventListener("click", () => { const [index, action] = button.dataset.reviewAction.split(":"); resolveReview(rows[Number(index)], action, button); }));
        } catch (error) { list.innerHTML = `<p class="empty-guided">${esc(error.message)}</p>`; }
    }

    async function waitForReviewUpdate(moleculeId) {
        for (let attempt = 0; attempt < 12; attempt += 1) {
            const data = await api("/api/quarantine");
            if (!(data.results || []).some((item) => item.molecule_id === moleculeId && item.al_status === "ANOMALY_QUARANTINE")) return true;
            await new Promise((resolve) => setTimeout(resolve, 150));
        }
        return false;
    }

    async function resolveReview(row, action, sourceButton) {
        if (!row || sourceButton?.disabled) return;
        document.querySelectorAll("#guided-review-list [data-review-action]").forEach((button) => { button.disabled = true; });
        try {
            await api("/api/quarantine/action", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ molecule_id: row.molecule_id, action, run_id: state.currentRun?.run_id || null, rationale: "Reviewed in Guided Mode." }) });
            const updated = await waitForReviewUpdate(row.molecule_id);
            if (!updated) throw new Error("The ledger did not confirm this decision. Please refresh the review queue.");
            notice(`${row.molecule_id} marked ${action === "RELEASE" ? "released" : "discarded"}.`);
            await loadGuidedReview();
        } catch (error) { notice(error.message, "error"); }
        finally { document.querySelectorAll("#guided-review-list [data-review-action]").forEach((button) => { button.disabled = false; }); }
    }

    async function openHistory() {
        $("past-runs-modal").hidden = false;
        const list = $("past-runs-list");
        list.innerHTML = `<p class="empty-guided">Loading saved runs…</p>`;
        try {
            const data = await api("/api/runs");
            const runs = data.results || [];
            list.innerHTML = runs.length ? runs.map((run, index) => `<div class="past-run"><div><strong>${esc(run.study_name || "Untitled study")}</strong><span>${esc(run.status)} · ${esc(run.target_pdb_id || "No target")} · ${esc(run.run_id)}</span></div><button class="back-button" data-resume-run="${index}">Resume</button></div>`).join("") : `<p class="empty-guided">No saved runs yet.</p>`;
            list.querySelectorAll("[data-resume-run]").forEach((button) => button.addEventListener("click", () => resumeRun(runs[Number(button.dataset.resumeRun)])));
        } catch (error) { list.innerHTML = `<p class="empty-guided">${esc(error.message)}</p>`; }
    }

    async function resumeRun(run) {
        $("past-runs-modal").hidden = true;
        state.currentRun = run;
        $("guided-study-name").value = run.study_name || "Untitled study";
        $("guided-hypothesis").value = run.hypothesis || "";
        const match = state.seeds.find((seed) => seed.seed_name === run.seed_name);
        selectSeed(match || { seed_name: run.seed_name, botanical_precursor: run.botanical_precursor, canonical_smiles: run.seed_smiles });
        if (run.target_pdb_id) $("guided-target-select").value = run.target_pdb_id;
        $("guided-metalloprotein").checked = Boolean(run.metalloprotein_flag);
        $("guided-cns").checked = Boolean(run.is_cns_target);
        updateTarget();
        activatePhase(run.status === "COMPLETED" ? "results" : "run");
    }

    function updateExpertPipeline(doc) {
        const panel = doc.getElementById("ethnogen-expert-pipeline");
        if (!panel) return;
        const monitor = doc.getElementById("run-monitor");
        const running = Boolean(monitor && !monitor.hidden);
        const percent = running ? (doc.getElementById("run-progress-percent")?.textContent || "0%") : "0%";
        const stage = running ? (doc.getElementById("monitor-stage")?.textContent || "Queued for screening") : "Awaiting launch";
        const fillWidth = running ? (doc.getElementById("run-progress-bar")?.style.width || "0%") : "0%";
        panel.querySelector("[data-expert-progress]").textContent = percent;
        panel.querySelector("[data-expert-stage]").textContent = stage;
        panel.querySelector("[data-expert-fill]").style.width = fillWidth;
        const rootStages = [...doc.querySelectorAll("#run-monitor [data-run-stage]")];
        panel.querySelectorAll("[data-expert-stage-marker]").forEach((marker) => {
            const rootMarker = rootStages.find((item) => item.dataset.runStage === marker.dataset.expertStageMarker);
            marker.classList.toggle("active", Boolean(rootMarker?.classList.contains("active")));
        });
    }

    function injectExpertPipeline(doc) {
        if (doc.getElementById("ethnogen-expert-pipeline")) { updateExpertPipeline(doc); return; }
        const runStep = doc.getElementById("step-run");
        const readyPanel = doc.getElementById("run-ready");
        if (!runStep || !readyPanel) return;
        const panel = doc.createElement("div");
        panel.id = "ethnogen-expert-pipeline";
        panel.innerHTML = `<div class="ethno-pipeline-head"><div><span>PIPELINE PROGRESS</span><strong data-expert-stage>Awaiting launch</strong></div><b data-expert-progress>0%</b></div><div class="ethno-pipeline-track"><i data-expert-fill></i></div><div class="ethno-pipeline-stages"><div data-expert-stage-marker="s-0"><b>S-0</b><span>Generate</span></div><div data-expert-stage-marker="s-1"><b>S-1—S-4.5</b><span>Filter</span></div><div data-expert-stage-marker="s-5"><b>S-5—S-7</b><span>Model + dock</span></div><div data-expert-stage-marker="s-8"><b>S-8</b><span>Synthesis</span></div></div>`;
        const style = doc.createElement("style");
        style.textContent = `#ethnogen-expert-pipeline{margin:0 0 18px;padding:22px;border:1px solid #cdd0c8;background:#fbfbf7}#ethnogen-expert-pipeline .ethno-pipeline-head{display:flex;align-items:end;justify-content:space-between;gap:18px}#ethnogen-expert-pipeline .ethno-pipeline-head span{display:block;color:#5e625d;font:500 .68rem 'DM Mono',monospace;letter-spacing:.1em}#ethnogen-expert-pipeline .ethno-pipeline-head strong{display:block;margin-top:7px;font-size:1rem}#ethnogen-expert-pipeline .ethno-pipeline-head b{font:500 1.5rem 'DM Mono',monospace}#ethnogen-expert-pipeline .ethno-pipeline-track{height:18px;border:1px solid #2b2d2b;padding:3px;margin:16px 0 13px;background:#f5f5f1}#ethnogen-expert-pipeline .ethno-pipeline-track i{display:block;width:0;height:100%;background:#2b2d2b;transition:width .35s ease}#ethnogen-expert-pipeline .ethno-pipeline-stages{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}#ethnogen-expert-pipeline .ethno-pipeline-stages div{min-height:58px;padding:9px;border:1px solid #cdd0c8;opacity:.52}#ethnogen-expert-pipeline .ethno-pipeline-stages div.active{background:#2b2d2b;color:#fff;border-color:#2b2d2b;opacity:1}#ethnogen-expert-pipeline .ethno-pipeline-stages b,#ethnogen-expert-pipeline .ethno-pipeline-stages span{display:block}#ethnogen-expert-pipeline .ethno-pipeline-stages b{font:500 .7rem 'DM Mono',monospace}#ethnogen-expert-pipeline .ethno-pipeline-stages span{font-size:.7rem;margin-top:5px}#run-monitor .run-stage-map{display:none}.brand-lockup .brand-mark,.brand-lockup span{display:none!important}.brand-lockup strong{font-size:1rem!important}.top-actions .mode-switch{display:none!important}@media(max-width:900px){#ethnogen-expert-pipeline .ethno-pipeline-stages{grid-template-columns:repeat(2,1fr)}}`;
        doc.head.appendChild(style);
        runStep.insertBefore(panel, readyPanel);
        const frame = $("codex-expert-frame");
        const Observer = doc.defaultView?.MutationObserver;
        const monitor = doc.getElementById("run-monitor");
        if (Observer && monitor) { frame._ethnogenPipelineObserver = new Observer(() => updateExpertPipeline(doc)); frame._ethnogenPipelineObserver.observe(monitor, { subtree: true, childList: true, attributes: true, attributeFilter: ["class", "style", "hidden"] }); }
        updateExpertPipeline(doc);
    }

    function syncExpertFrame(attempt = 0) {
        const frame = $("codex-expert-frame");
        const doc = frame.contentDocument;
        if (!doc || !doc.getElementById("study-name")) {
            if (attempt < 20) setTimeout(() => syncExpertFrame(attempt + 1), 300);
            return;
        }
        injectExpertPipeline(doc);
        const setValue = (id, value, eventName = "input") => { const element = doc.getElementById(id); if (!element) return; element.value = value ?? ""; element.dispatchEvent(new Event(eventName, { bubbles: true })); };
        setValue("study-name", $("guided-study-name").value);
        setValue("hypothesis", $("guided-hypothesis").value);
        const target = doc.getElementById("target-select");
        if (target && $("guided-target-select").value) { target.value = $("guided-target-select").value; target.dispatchEvent(new Event("change", { bubbles: true })); }
        const expertToggle = doc.getElementById("expert-mode-toggle");
        if (expertToggle && !expertToggle.checked) { expertToggle.checked = true; expertToggle.dispatchEvent(new Event("change", { bubbles: true })); }
        if (state.selectedSeed) {
            const card = [...doc.querySelectorAll("#seed-results [data-seed]")].find((button) => button.dataset.seed === state.selectedSeed.seed_name);
            if (card) card.click();
            else {
                const seedSearch = doc.getElementById("seed-search");
                if (seedSearch && attempt === 0) { seedSearch.value = state.selectedSeed.seed_name; seedSearch.dispatchEvent(new Event("input", { bubbles: true })); }
                if (attempt < 20) setTimeout(() => syncExpertFrame(attempt + 1), 300);
            }
        }
    }

    document.querySelectorAll("[data-start-mode]").forEach((button) => button.addEventListener("click", () => showMode(button.dataset.startMode)));
    document.querySelectorAll("[data-guided-next]").forEach((button) => button.addEventListener("click", () => activatePhase(button.dataset.guidedNext)));
    document.querySelectorAll("[data-guided-back]").forEach((button) => button.addEventListener("click", () => activatePhase(button.dataset.guidedBack)));
    document.querySelectorAll("[data-open-history]").forEach((button) => button.addEventListener("click", openHistory));
    document.querySelectorAll("[data-close-history]").forEach((button) => button.addEventListener("click", () => { $("past-runs-modal").hidden = true; }));
    $("guided-expert-button").addEventListener("click", () => showMode("expert"));
    $("expert-guided-button").addEventListener("click", () => showMode("guided"));
    $("guided-seed-search").addEventListener("input", () => { state.seedPage = 0; renderSeeds(); });
    $("guided-seed-prev").addEventListener("click", () => { state.seedPage -= 1; renderSeeds(); });
    $("guided-seed-next").addEventListener("click", () => { state.seedPage += 1; renderSeeds(); });
    $("guided-target-select").addEventListener("change", updateTarget);
    $("guided-launch-run").addEventListener("click", launchRun);
    $("guided-refresh-results").addEventListener("click", loadGuidedResults);
    $("codex-expert-frame").addEventListener("load", () => syncExpertFrame());

    loadSeeds();
    loadTargets();
    setTimeout(() => { $("codex-loading").hidden = true; $("codex-welcome").hidden = false; }, 900);
});
