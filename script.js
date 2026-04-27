document.addEventListener('DOMContentLoaded', () => {
    // Overlays
    const detailOverlay = document.getElementById('detail-overlay');
    const archiveOverlay = document.getElementById('archive-overlay');
    const aboutOverlay = document.getElementById('about-overlay');
    const scrapOverlay = document.getElementById('scrap-overlay');

    // Close logic
    function closeOverlay(el) {
        el.classList.remove('active');
        document.body.style.overflow = ''; 
        setTimeout(() => el.scrollTo(0, 0), 800);
    }
    document.querySelectorAll('.close-btn').forEach(btn => {
        btn.addEventListener('click', (e) => closeOverlay(e.target.parentElement));
    });

    // Navigation Open logic
    function openOverlay(el) {
        document.body.style.overflow = 'hidden';
        el.classList.add('active');
    }
    document.getElementById('works-link').addEventListener('click', (e) => { e.preventDefault(); openOverlay(archiveOverlay); });
    document.getElementById('about-link').addEventListener('click', (e) => { e.preventDefault(); openOverlay(aboutOverlay); });
    document.getElementById('scrap-link').addEventListener('click', (e) => { e.preventDefault(); openOverlay(scrapOverlay); });

    // 1. Render Main Grid (Thumbnails)
    if (typeof portfolioData !== 'undefined') {
        const galleryGrid = document.getElementById('gallery');
        galleryGrid.innerHTML = '';
        portfolioData.forEach(item => {
            const gridItem = document.createElement('div');
            gridItem.className = 'grid-item';
            
            const img = document.createElement('img');
            img.src = item.thumbnail;
            img.loading = 'lazy';
            
            gridItem.appendChild(img);
            gridItem.addEventListener('click', () => openDetailView(item));
            galleryGrid.appendChild(gridItem);
        });
        renderArchive('year'); // Init archive
    }

    // 2. Render Archive Tree (Works)
    const archiveListContainer = document.getElementById('archive-list');
    function renderArchive(mode = 'year') {
        archiveListContainer.innerHTML = '';
        let grouped = {};
        
        if (mode === 'year') {
            grouped = portfolioData.reduce((acc, item) => {
                const y = item.year || 'Unknown';
                if (!acc[y]) acc[y] = [];
                acc[y].push(item);
                return acc;
            }, {});
        } else if (mode === 'concept') {
            portfolioData.forEach(item => {
                const tags = (item.tags && item.tags.length > 0) ? item.tags : ['Uncategorized'];
                tags.forEach(tag => {
                    if (!grouped[tag]) grouped[tag] = [];
                    grouped[tag].push(item);
                });
            });
        }

        let keys = Object.keys(grouped);
        if (mode === 'year') keys.sort((a,b) => b - a);
        else keys.sort();

        keys.forEach((key, index) => {
            const groupWrapper = document.createElement('div');
            const groupHeader = document.createElement('h3');
            groupHeader.className = 'archive-year';
            groupHeader.textContent = mode === 'concept' ? `# ${key}` : key;
            
            const episodesContainer = document.createElement('div');
            episodesContainer.className = 'archive-episodes';
            
            grouped[key].forEach(item => {
                const epItem = document.createElement('div');
                epItem.className = 'archive-episode-item';
                epItem.innerHTML = `<img src="${item.thumbnail}" class="archive-episode-thumb"><span class="archive-episode-title">${item.title}</span>`;
                epItem.addEventListener('click', () => { closeOverlay(archiveOverlay); openDetailView(item); });
                episodesContainer.appendChild(epItem);
            });

            groupHeader.addEventListener('click', () => {
                groupHeader.classList.toggle('active');
                episodesContainer.classList.toggle('active');
            });
            
            if (index === 0) {
                groupHeader.classList.add('active');
                episodesContainer.classList.add('active');
            }

            groupWrapper.appendChild(groupHeader);
            groupWrapper.appendChild(episodesContainer);
            archiveListContainer.appendChild(groupWrapper);
        });
    }

    const tYear = document.getElementById('toggle-year');
    const tConcept = document.getElementById('toggle-concept');
    if (tYear && tConcept) {
        tYear.addEventListener('click', () => { tYear.classList.add('active'); tConcept.classList.remove('active'); renderArchive('year'); });
        tConcept.addEventListener('click', () => { tConcept.classList.add('active'); tYear.classList.remove('active'); renderArchive('concept'); });
    }

    // 3. Open Detail View
    function openDetailView(data) {
        document.body.style.overflow = 'hidden'; 
        document.getElementById('detail-title').textContent = data.title;
        document.getElementById('detail-desc').textContent = data.description;
        
        const detailImagesContainer = document.getElementById('detail-images');
        detailImagesContainer.innerHTML = '';
        data.images.forEach(url => {
            const imgElement = document.createElement('img');
            imgElement.src = url;
            imgElement.loading = 'lazy';
            detailImagesContainer.appendChild(imgElement);
        });

        if (data.location && data.location.trim() !== "") {
            const mapContainer = document.createElement('div');
            mapContainer.className = 'map-wrapper';
            mapContainer.innerHTML = `
                <div class="map-label">Location Record</div>
                <iframe class="detail-map" src="https://maps.google.com/maps?q=${encodeURIComponent(data.location)}&t=&z=15&ie=UTF8&iwloc=&output=embed"></iframe>
                <div class="map-address">${data.location}</div>
            `;
            detailImagesContainer.appendChild(mapContainer);
        }

        detailOverlay.classList.add('active');
    }

    // 4. Render Scrapbook
    if (typeof scrapData !== 'undefined') {
        const sGrid = document.getElementById('scrap-grid');
        sGrid.innerHTML = '';
        const sorted = [...scrapData].reverse(); // newest first
        sorted.forEach(scrap => {
            const d = document.createElement('div');
            d.className = 'scrap-item';
            if(scrap.link) d.classList.add('clickable');
            
            let html = '';
            if (scrap.image) {
                html += `<img src="${scrap.image}" loading="lazy">`;
            }
            if (scrap.memo || !scrap.image) { // show memo box if memo exists or no image
                const memoText = scrap.memo ? scrap.memo : (scrap.link ? "🔗 URL Link" : "");
                html += `<div class="scrap-memo">${memoText}</div>`;
            }
            d.innerHTML = html;
            
            if (scrap.link) {
                d.addEventListener('click', () => { window.open(scrap.link, '_blank'); });
            }
            sGrid.appendChild(d);
        });
    }
});
