import os
import json
import re
import time
import threading
import webbrowser
from flask import Flask, request, jsonify

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=BASE_DIR, static_url_path='')
IMAGES_DIR = os.path.join(BASE_DIR, 'images')
DATA_JS = os.path.join(BASE_DIR, 'data.js')
SCRAPS_JS = os.path.join(BASE_DIR, 'scraps.js')

os.makedirs(IMAGES_DIR, exist_ok=True)

def read_data(filepath, var_name):
    if not os.path.exists(filepath): return []
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    match = re.search(f'const\s+{var_name}\s*=\s*(\\[.*?\\]);', content, re.DOTALL)
    if match:
        try: return json.loads(match.group(1))
        except: pass
    return []

def write_data(filepath, var_name, data_array, comment=""):
    new_json_str = json.dumps(data_array, indent=4, ensure_ascii=False)
    new_content = f"{comment}\nconst {var_name} = {new_json_str};"
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content.strip())

ADMIN_HTML = """
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Portfolio & Scrapbook Editor</title>
<style>
    body { background: #000; color: #fff; font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif; font-weight: 300; padding: 40px 20px; margin: 0; }
    .container { max-width: 1000px; margin: 0 auto; }
    
    /* Tabs */
    .tab-btns { display: flex; gap: 0; margin-bottom: 40px; border-bottom: 1px solid #333; }
    .tab-btn { flex: 1; background: transparent; color: #666; padding: 20px; font-size: 1.2rem; cursor: pointer; border: none; border-bottom: 2px solid transparent; letter-spacing: 0.1em; transition: 0.3s; margin-top: 0; font-weight: 300;}
    .tab-btn:hover { color: #aaa; }
    .tab-btn.active { color: #fff; border-bottom: 2px solid #fff; font-weight: 400;}
    .tab-content { display: none; gap: 40px; flex-wrap: wrap; }
    .tab-content.active { display: flex; }
    
    .col { flex: 1; min-width: 320px; }
    h1, h2 { font-weight: 200; font-size: 1.8rem; letter-spacing: 0.1em; border-bottom: 1px solid #333; padding-bottom: 20px; margin-bottom: 30px; }
    label { display: block; margin-top: 25px; color: #888; font-size: 0.85em; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 8px;}
    input[type="text"], input[type="number"], textarea { width: 100%; background: #0a0a0a; border: 1px solid #333; color: #fff; padding: 15px; box-sizing: border-box; font-family: inherit; font-size: 1rem; transition: border-color 0.3s; }
    input[type="text"]:focus, input[type="number"]:focus, textarea:focus { outline: none; border-color: #777; }
    input[type="file"] { width: 100%; background: #0a0a0a; border: 1px solid #333; color: #fff; padding: 15px; box-sizing: border-box; cursor: pointer; }
    button[type="submit"] { width: 100%; background: #fff; color: #000; border: none; padding: 18px; margin-top: 40px; cursor: pointer; font-size: 1rem; letter-spacing: 0.2em; text-transform: uppercase; font-weight: bold; transition: background 0.3s; }
    button[type="submit"]:hover { background: #ccc; }
    
    /* Manage Section */
    .post-item { border: 1px solid #333; padding: 20px; margin-bottom: 15px; background: #0a0a0a; display: flex; flex-direction: column; gap: 15px; transition: border-color 0.3s; }
    .post-item:hover { border-color: #555; }
    .post-info h3 { margin: 0 0 5px 0; font-size: 1.2rem; font-weight: 400; }
    .post-info p { margin: 0; font-size: 0.85rem; color: #888; letter-spacing: 0.05em; line-height: 1.4;}
    .post-actions { display: flex; gap: 10px; }
    .btn-small { padding: 10px 15px; margin: 0; font-size: 0.8rem; width: auto; background: #222; color: #fff; flex: 1; border: none; cursor:pointer;}
    .btn-small.danger { background: #4a1111; }
    .btn-small:hover { background: #444; }
    .btn-small.danger:hover { background: #ff3333; }

    /* Modal for Editing */
    #editModal { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.85); z-index: 1000; overflow-y: auto; padding: 20px; box-sizing: border-box; backdrop-filter: blur(5px); }
    #editModal.active { display: block; }
    .modal-content { max-width: 600px; margin: 40px auto; background: #050505; border: 1px solid #333; padding: 40px; box-shadow: 0 0 50px rgba(0,0,0,0.5); }
    .close-modal { background: #222; color: #fff; margin-top: 15px; width:100%; padding:15px; border:none; cursor:pointer; }
</style>
</head>
<body>
<div class="container">
    <div class="tab-btns">
        <button class="tab-btn active" onclick="switchTab('works')">WORKS (포트폴리오)</button>
        <button class="tab-btn" onclick="switchTab('scraps')">SCRAPBOOK (스크랩북)</button>
        <button class="tab-btn" onclick="window.close()" style="flex:0.8; color:#888; text-align:right; text-decoration:none; font-size:0.9rem; letter-spacing:0.05em; background:transparent; border:none; cursor:pointer;">↗ BACK TO WEBSITE (닫기)</button>
    </div>

    <!-- WORKS TAB -->
    <div id="tab-works" class="tab-content active">
        <div class="col">
            <h2>NEW ARCHIVE</h2>
            <form id="uploadForm">
                <label>Year (연도)</label>
                <input type="number" name="year" value="2026" required>
                
                <label>Title (제목)</label>
                <input type="text" name="title" required placeholder="예: 안도 다다오를 기리며">
                
                <label>Location (지도 위치 - 선택)</label>
                <input type="text" name="location">
                
                <label>Tags (개념 태그 - 쉼표로 구분)</label>
                <input type="text" name="tags" placeholder="빛, 콘크리트">
                
                <label>Description (본문/설명)</label>
                <textarea name="description" rows="6" required></textarea>
                
                <label>Thumbnail (메인 썸네일 사진)</label>
                <input type="file" name="thumbnail" accept="image/*" required>
                
                <label>Episode Photos (상세 사진 여러 장 동시 첨부)</label>
                <input type="file" name="images" accept="image/*" multiple required>
                
                <button type="submit">PUBLISH ARCHIVE</button>
            </form>
        </div>
        <div class="col">
            <h2>MANAGE ARCHIVES</h2>
            <div id="postsList">
                <p style="color:#555; font-size:0.9rem;">Loading past entries...</p>
            </div>
        </div>
    </div>

    <!-- SCRAPS TAB -->
    <div id="tab-scraps" class="tab-content">
        <div class="col">
            <h2>NEW SCRAP</h2>
            <form id="scrapForm">
                <label>Link (URL / 레퍼런스 주소 - 선택)</label>
                <input type="text" name="link" placeholder="https://...">
                
                <label>Memo (짧은 메모 - 선택)</label>
                <textarea name="memo" rows="4" placeholder="어떤 영감을 받았는지 기록하세요."></textarea>
                
                <label>Image (사진 1장 - 선택)</label>
                <input type="file" name="image" accept="image/*">
                
                <button type="submit">SAVE SCRAP</button>
            </form>
        </div>
        <div class="col">
            <h2>MANAGE SCRAPS</h2>
            <div id="scrapsList">
                <p style="color:#555; font-size:0.9rem;">Loading past scraps...</p>
            </div>
        </div>
    </div>
</div>

<div id="editModal">
    <div class="modal-content">
        <h2>EDIT ARCHIVE</h2>
        <form id="editForm">
            <input type="hidden" id="edit-id">
            <label>Year</label><input type="number" id="edit-year" required>
            <label>Title</label><input type="text" id="edit-title" required>
            <label>Location</label><input type="text" id="edit-location">
            <label>Tags</label><input type="text" id="edit-tags">
            <label>Description</label><textarea id="edit-description" rows="6" required></textarea>
            
            <button type="submit" style="background:#4CAF50; color:#fff;">UPDATE ARCHIVE</button>
            <button type="button" class="close-modal" onclick="closeModal()">CANCEL</button>
        </form>
    </div>
</div>

<script>
function switchTab(tabId) {
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
    
    event.currentTarget.classList.add('active');
    document.getElementById('tab-' + tabId).classList.add('active');
}

// ---------------- WORKS LOGIC ----------------
async function loadPosts() {
    const res = await fetch('/api/data');
    const data = await res.json();
    const list = document.getElementById('postsList');
    list.innerHTML = '';
    if (data.length === 0) { list.innerHTML = '<p style="color:#555;">No archives.</p>'; return; }
    
    data.forEach(p => {
        const div = document.createElement('div');
        div.className = 'post-item';
        const tagsString = p.tags && Array.isArray(p.tags) ? p.tags.join(', ') : (p.tags || 'None');
        div.innerHTML = `
            <div class="post-info">
                <h3>${p.title}</h3>
                <p>${p.year} | TAGS: ${tagsString}</p>
            </div>
            <div class="post-actions">
                <button class="btn-small" onclick='openEdit(${JSON.stringify(p).replace(/'/g, "&#39;")})'>EDIT</button>
                <button class="btn-small danger" onclick='deletePost("${p.id}")'>DELETE</button>
            </div>
        `;
        list.appendChild(div);
    });
}
function openEdit(p) {
    document.getElementById('edit-id').value = p.id;
    document.getElementById('edit-title').value = p.title;
    document.getElementById('edit-year').value = p.year;
    document.getElementById('edit-location').value = p.location || '';
    document.getElementById('edit-tags').value = Array.isArray(p.tags) ? p.tags.join(', ') : (p.tags || '');
    document.getElementById('edit-description').value = p.description || '';
    document.getElementById('editModal').classList.add('active');
}
function closeModal() { document.getElementById('editModal').classList.remove('active'); }
document.getElementById('editForm').onsubmit = async (e) => {
    e.preventDefault();
    const res = await fetch('/api/update', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            id: document.getElementById('edit-id').value,
            year: document.getElementById('edit-year').value,
            title: document.getElementById('edit-title').value,
            location: document.getElementById('edit-location').value,
            tags: document.getElementById('edit-tags').value,
            description: document.getElementById('edit-description').value
        })
    });
    if (res.ok) { closeModal(); loadPosts(); } else { alert('Failed'); }
}
async function deletePost(id) {
    if(!confirm('진짜 지웁니까?')) return;
    const res = await fetch('/api/delete/' + id, {method: 'DELETE'});
    if(res.ok) loadPosts();
}
document.getElementById('uploadForm').onsubmit = async (e) => {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.textContent = 'UPLOADING...';
    try {
        const res = await fetch('/upload', { method: 'POST', body: new FormData(e.target) });
        if (res.ok) { btn.textContent = 'PUBLISH'; e.target.reset(); loadPosts(); }
    } catch { btn.textContent = 'PUBLISH'; }
};

// ---------------- SCRAPBOOK LOGIC ----------------
async function loadScraps() {
    const res = await fetch('/api/scraps');
    const data = await res.json();
    const list = document.getElementById('scrapsList');
    list.innerHTML = '';
    if (data.length === 0) { list.innerHTML = '<p style="color:#555;">No scraps.</p>'; return; }
    
    data.forEach((s, idx) => {
        const div = document.createElement('div');
        div.className = 'post-item';
        div.innerHTML = `
            <div class="post-info">
                ${s.memo ? `<p style="color:#fff; font-size:1rem; margin-bottom:5px;">${s.memo}</p>` : ''}
                ${s.link ? `<p><a href="${s.link}" target="_blank" style="color:#00aaff;">Link</a></p>` : ''}
                ${s.image ? `<p style="margin-top:5px;">[Image Attached]</p>` : ''}
            </div>
            <div class="post-actions">
                <button class="btn-small danger" onclick='deleteScrap("${idx}")'>DELETE</button>
            </div>
        `;
        list.appendChild(div);
    });
}
document.getElementById('scrapForm').onsubmit = async (e) => {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.textContent = 'SAVING...';
    try {
        const res = await fetch('/upload_scrap', { method: 'POST', body: new FormData(e.target) });
        if (res.ok) { btn.textContent = 'SAVE SCRAP'; e.target.reset(); loadScraps(); }
    } catch { btn.textContent = 'SAVE SCRAP'; }
};
async function deleteScrap(idx) {
    if(!confirm('스크랩을 지울까요?')) return;
    const res = await fetch('/api/delete_scrap/' + idx, {method: 'DELETE'});
    if(res.ok) loadScraps();
}

loadPosts();
loadScraps();
</script>
</body>
</html>
"""

@app.route('/')
def home():
    return app.send_static_file('index.html')

@app.route('/editor')
def admin(): 
    return ADMIN_HTML

# ==== WORKS API ====
@app.route('/api/data', methods=['GET'])
def get_data(): 
    return jsonify(read_data(DATA_JS, 'portfolioData'))

@app.route('/api/update', methods=['POST'])
def update_data():
    req = request.json
    data = read_data(DATA_JS, 'portfolioData')
    for item in data:
        if item.get('id') == req.get('id'):
            item['title'] = req.get('title')
            item['year'] = int(req.get('year'))
            item['location'] = req.get('location')
            item['description'] = req.get('description')
            tags_raw = req.get('tags', '')
            item['tags'] = [t.strip() for t in tags_raw.split(',') if t.strip()]
            write_data(DATA_JS, 'portfolioData', data, "// Structure: id, year, title, location, tags, description, thumbnail, images")
            return jsonify({"success": True})
    return jsonify({"error": "Not found"}), 404

@app.route('/api/delete/<post_id>', methods=['DELETE'])
def delete_data(post_id):
    data = read_data(DATA_JS, 'portfolioData')
    new_data = [item for item in data if item.get('id') != post_id]
    write_data(DATA_JS, 'portfolioData', new_data, "// Structure: id, year, title, location, tags, description, thumbnail, images")
    return jsonify({"success": True})

@app.route('/upload', methods=['POST'])
def upload():
    try:
        title = request.form.get('title')
        year = int(request.form.get('year', 2026))
        location = request.form.get('location', '')
        tags_raw = request.form.get('tags', '')
        description = request.form.get('description')
        tags_list = [t.strip() for t in tags_raw.split(',') if t.strip()]
        
        thumb_file = request.files.get('thumbnail')
        ep_files = request.files.getlist('images')

        thumb_url = ""
        if thumb_file and thumb_file.filename:
            file_ext = thumb_file.filename.split('.')[-1]
            filename = f"thumb_{int(time.time())}.{file_ext}"
            thumb_file.save(os.path.join(IMAGES_DIR, filename))
            thumb_url = f"images/{filename}"

        images_urls = []
        for idx, f in enumerate(ep_files):
            if f and f.filename:
                file_ext = f.filename.split('.')[-1]
                filename = f"ep_{int(time.time())}_{idx}.{file_ext}"
                f.save(os.path.join(IMAGES_DIR, filename))
                images_urls.append(f"images/{filename}")

        data_array = read_data(DATA_JS, 'portfolioData')
        new_item = {
            "id": f"p{int(time.time())}",
            "year": year,
            "title": title,
            "location": location,
            "tags": tags_list,
            "description": description,
            "thumbnail": thumb_url,
            "images": images_urls
        }
        data_array.insert(0, new_item)
        write_data(DATA_JS, 'portfolioData', data_array, "// Structure: id, year, title, location, tags, description, thumbnail, images")
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==== SCRAPBOOK API ====
@app.route('/api/scraps', methods=['GET'])
def get_scraps(): 
    return jsonify(read_data(SCRAPS_JS, 'scrapData'))

@app.route('/upload_scrap', methods=['POST'])
def upload_scrap():
    try:
        link = request.form.get('link', '')
        memo = request.form.get('memo', '')
        img_file = request.files.get('image')
        
        img_url = ""
        if img_file and img_file.filename:
            file_ext = img_file.filename.split('.')[-1]
            filename = f"scrap_{int(time.time())}.{file_ext}"
            img_file.save(os.path.join(IMAGES_DIR, filename))
            img_url = f"images/{filename}"
            
        data_array = read_data(SCRAPS_JS, 'scrapData')
        new_item = {"link": link, "memo": memo, "image": img_url}
        data_array.append(new_item)
        write_data(SCRAPS_JS, 'scrapData', data_array, "// Scraps data")
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/delete_scrap/<int:idx>', methods=['DELETE'])
def delete_scrap(idx):
    data = read_data(SCRAPS_JS, 'scrapData')
    if 0 <= idx < len(data):
        del data[idx]
        write_data(SCRAPS_JS, 'scrapData', data, "// Scraps data")
    return jsonify({"success": True})

def open_browser():
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:5000")

if __name__ == '__main__':
    # Make sure scraps.js exists physically too
    if not os.path.exists(SCRAPS_JS):
        write_data(SCRAPS_JS, 'scrapData', [], "// Scraps data")
    threading.Thread(target=open_browser).start()
    app.run(port=5000, debug=False)
