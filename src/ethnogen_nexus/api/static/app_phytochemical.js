document.addEventListener("DOMContentLoaded", async () => {
    let RDKit = null;
    let dbData = [];
    let precursors = new Set();
    
    const elements = {
        seedList: document.getElementById('seed-list'),
        searchInput: document.getElementById('search-input'),
        precursorFilter: document.getElementById('precursor-filter'),
        detailPanel: document.getElementById('detail-panel'),
        placeholderMsg: document.querySelector('.placeholder-msg'),
        detailsContent: document.getElementById('seed-details'),
        dbStats: document.getElementById('db-stats'),
        
        detailName: document.getElementById('detail-name'),
        detailPrecursor: document.getElementById('detail-precursor'),
        detailSmiles: document.getElementById('detail-smiles'),
        structureSvg: document.getElementById('structure-svg'),
    };

    // Initialize Application
    async function init() {
        try {
            // Load RDKit
            window.initRDKitModule().then(function (rdkitModule) {
                RDKit = rdkitModule;
                console.log("RDKit loaded successfully");
            });

            // Fetch Data
            const res = await fetch('/api/phytochemicals');
            if (!res.ok) throw new Error("Failed to load inventory");
            dbData = await res.json();
            
            // Extract Precursors & Build Filter
            dbData.forEach(item => {
                const preList = item.botanical_precursor.split(',').map(s => s.trim());
                preList.forEach(p => precursors.add(p));
            });
            
            Array.from(precursors).sort().forEach(p => {
                const opt = document.createElement('option');
                opt.value = p;
                opt.textContent = p;
                elements.precursorFilter.appendChild(opt);
            });

            elements.dbStats.innerHTML = `<span class="stat-badge">${dbData.length} Seeds Loaded</span>`;
            
            renderList(dbData);
            
            // Event Listeners
            elements.searchInput.addEventListener('input', debounce(handleFilter, 300));
            elements.precursorFilter.addEventListener('change', handleFilter);
            
        } catch (error) {
            console.error("Initialization Error:", error);
            elements.seedList.innerHTML = `<div style="padding:1rem;color:#f87171;">Failed to load data. Ensure server is running.</div>`;
        }
    }

    function renderList(items) {
        elements.seedList.innerHTML = '';
        if(items.length === 0) {
            elements.seedList.innerHTML = `<div style="padding:1rem;color:#94a3b8;text-align:center;">No matching seeds found</div>`;
            return;
        }
        
        // Render first 200 to prevent DOM lag, just for visualization
        const toRender = items.slice(0, 200);
        
        toRender.forEach((item, index) => {
            const div = document.createElement('div');
            div.className = 'seed-item';
            div.style.animationDelay = `${index * 0.02}s`;
            
            div.innerHTML = `
                <h4>${item.seed_name}</h4>
                <p>${item.botanical_precursor}</p>
            `;
            
            div.addEventListener('click', () => {
                document.querySelectorAll('.seed-item').forEach(el => el.classList.remove('active'));
                div.classList.add('active');
                showDetails(item);
            });
            
            elements.seedList.appendChild(div);
        });
    }

    function handleFilter() {
        const query = elements.searchInput.value.toLowerCase();
        const precursor = elements.precursorFilter.value;
        
        const filtered = dbData.filter(item => {
            const matchSearch = item.seed_name.toLowerCase().includes(query) || 
                                item.botanical_precursor.toLowerCase().includes(query) ||
                                item.canonical_smiles.toLowerCase().includes(query);
            const matchPrecursor = precursor === 'all' || item.botanical_precursor.includes(precursor);
            
            return matchSearch && matchPrecursor;
        });
        
        renderList(filtered);
    }

    function showDetails(item) {
        elements.placeholderMsg.classList.add('hidden');
        elements.detailsContent.classList.remove('hidden');
        
        elements.detailName.textContent = item.seed_name;
        elements.detailPrecursor.textContent = item.botanical_precursor;
        elements.detailSmiles.textContent = item.canonical_smiles;
        
        renderStructure(item.canonical_smiles);
    }

    function renderStructure(smiles) {
        if (!RDKit) {
            elements.structureSvg.innerHTML = `<p style="color:#94a3b8">RDKit loading...</p>`;
            return;
        }
        
        try {
            const mol = RDKit.get_mol(smiles);
            const svg = mol.get_svg(400, 300);
            
            // Quick hack to make RDKit SVG dark-mode friendly
            let darkSvg = svg
                .replace(/<rect[^>]*fill='#FFFFFF'[^>]*>/, "<rect fill='transparent'") // transparent bg
                .replace(/stroke-width='2.0'/g, "stroke-width='3.0'") // Thicker bonds
                .replace(/stroke='#000000'/g, "stroke='#f8fafc'")     // White bonds
                .replace(/#000000/g, "#f8fafc");                       // White atoms text
                
            elements.structureSvg.innerHTML = darkSvg;
            mol.delete();
        } catch (e) {
            console.error("RDKit rendering failed:", e);
            elements.structureSvg.innerHTML = `<p style="color:#f87171">Structure could not be rendered</p>`;
        }
    }

    function debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => { clearTimeout(timeout); func(...args); };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    init();
});
