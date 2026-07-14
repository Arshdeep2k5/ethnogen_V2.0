---
title: "EthnoGen UI Bug Investigation Report"
status: "Historical"
version: "1.0"
phase: "Shortcut_Discovery"
date_created: "2026-07-05"
date_last_validated: "2026-07-05"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["bug-report", "ui", "api"]
---

# EthnoGen Nexus v2.1 — Nord-Obsidian Minimalist Dashboard UI/UX Audit & Stress Test Report

This report documents the static frontend audit and API stress test findings for the Minimalist Dashboard (`/minimal`). 

---

## 🔴 Critical Data/JS Errors

### 1. Unhandled Nulls in Database Row Rendering (Crash Risk)
*   **Location:** `src/ethnogen_nexus/api/static/app_minimal.js` (`loadLedger` and `loadQuarantine` functions)
*   **Description:** The functions perform `.toFixed(2)` on `row.predicted_pkd` without checking if the value is `null` or `undefined`.
*   **Impact:** If a record in the database has a null `predicted_pkd` (e.g., failed inference or bypass), the JavaScript thread will crash, preventing the table from rendering entirely.
*   **Code Reference:**
    ```javascript
    <td>${row.predicted_pkd.toFixed(2)}</td> // Crash risk if null
    ```

### 2. Retrosynthesis Recipe JSON Parse Crash Risk
*   **Location:** `src/ethnogen_nexus/api/static/app_minimal.js` (`renderRetrosynthesisTimeline` function)
*   **Description:** The timeline parsing has a try/catch block for `JSON.parse`, but if `row.synthesis_recipe_json` is the string `"null"` or empty, `JSON.parse` returns `null`. The subsequent code checks `steps.length` without checking if `steps` is null.
*   **Impact:** A `TypeError: Cannot read properties of null (reading 'length')` will throw and halt JS execution in the details panel.
*   **Code Reference:**
    ```javascript
    steps = JSON.parse(row.synthesis_recipe_json); // Returns null if row.synthesis_recipe_json is "null"
    ...
    if (steps.length === 0) { // Crashes here
    ```

### 3. Missing ADMET Data-Binding Key (`fraction_sp3` vs `fsp3`)
*   **Location:** `src/ethnogen_nexus/api/static/app_minimal.js` (`showLedgerDetails` vs `updateADMETGauges` functions)
*   **Description:** In `showLedgerDetails`, the ADMET object passed to `updateADMETGauges` does not include `fsp3` or `fraction_sp3`.
*   **Impact:** Inside `updateADMETGauges`, `props.fsp3` is undefined, causing it to always fall back to the default value of `0.4` for ledger details. The actual `fraction_sp3` value stored in the database is completely ignored.
*   **Code Reference:**
    ```javascript
    // in showLedgerDetails:
    updateADMETGauges({
        qed: row.qed_score || 0.5,
        logp: row.fraction_sp3 ? row.fraction_sp3 * 5.0 : 2.5,
        logs_solubility: row.logs_solubility || -3.5
        // MISSING: fsp3: row.fraction_sp3
    });
    ```

### 4. Unhandled Nulls in Synergy Rendering
*   **Location:** `src/ethnogen_nexus/api/static/app_minimal.js` (`loadSynergy` function)
*   **Description:** The code executes `(row.xgboost_shield_prob * 100).toFixed(1)` directly.
*   **Impact:** If `xgboost_shield_prob` is null in the database, this calculation will evaluate to `NaN.toFixed(1)` or crash, leading to a broken Synergy tab.

---

## 🟠 Visual & Layout Glitches

### 1. SVG Radar Chart Label Clipping on Small Viewports
*   **Location:** `src/ethnogen_nexus/api/static/index_minimal.html` (`<svg id="admet-radar">` definition)
*   **Description:** The SVG text labels for QED, LogP, ESOL, and Fsp3 are positioned very close to the boundaries of the `viewBox="0 0 100 100"` (e.g., `y="8"` for QED, `x="93"` for LogP).
*   **Impact:** Depending on font rendering and container scaling, the text labels often get cut off at the edges of the SVG box.
*   **Code Reference:**
    ```html
    <text x="50" y="8" ...>QED</text>
    <text x="93" y="52" ...>LogP</text>
    ```

### 2. Table Column Text Clipping with Fixed Widths
*   **Location:** `src/ethnogen_nexus/api/static/styles_minimal.css`
*   **Description:** While tables are now scrollable and use `table-layout: fixed;`, the lack of explicit column-width allocations (`<colgroup>` or `th { width: ... }`) causes the browser to evenly distribute columns.
*   **Impact:** Columns containing long SMILES strings or Molecule IDs are heavily truncated with ellipses, while short fields (like Target PDB) have excess empty space.

---

## 🟡 UX & Stress Test Warnings

### 1. Lack of Asynchronous Request Cancellation (Race Conditions)
*   **Description:** When a user rapidly clicks through ledger or seed rows, multiple asynchronous `fetch()` requests for `/api/molecule-3d` and `/api/seed-properties` are dispatched in parallel.
*   **Impact:** Since network responses can resolve out of order, the details drawer can render data from a previously clicked row after the user has already selected a different row (state bleeding).
*   **Solution Needed:** Implement an `AbortController` in JS to cancel outstanding fetch requests before initiating new ones.

### 2. No Loading Indicators for Asynchronous Panel Updates
*   **Description:** When a row is selected, the details panel opens immediately, but the 3D model and ADMET gauges take time to fetch and render.
*   **Impact:** There is no spinner or skeleton loader. The user sees the old molecule's details or a blank box for several hundred milliseconds, leading to a disjointed user experience.

### 3. API Error Code Handling (500 instead of 400)
*   **Location:** `/api/render-molecule` in `src/ethnogen_nexus/api/server.py`
*   **Description:** In our stress test, querying `/api/render-molecule?smiles=INVALID_SMILES` returned an HTTP 500 error: `{"detail":"Failed to render molecule: 400: Invalid SMILES string"}`.
*   **Impact:** The API uses a generic exception block that translates client-side validation failures (invalid SMILES) into an HTTP 500 Internal Server Error, which violates clean API design guidelines.
