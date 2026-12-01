# AlameeereCinema - Unified gateway for the seven supplied source scripts.
# Keep all seven original .py files in the same folder as this file.
import os, sys, json, importlib.util, traceback
from pathlib import Path
from flask import Flask, request, jsonify, Response

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

FILES = {
    'akwam': 'akwam.py',
    'myseed': 'myseed.py',
    'wecima': 'We Sima.py',
    'shoffree': 'شوف فري.py',
    'cimawbas': 'سيما وبس.py',
    'shooflive': 'شوف لايف.py',
    'aloytv': 'aloytv سكربت موقع.py',
}
LABELS = {
    'akwam': 'أكوام', 'myseed': 'ماي سيد', 'wecima': 'وي سيما',
    'shoffree': 'شوف فري', 'cimawbas': 'سيما وبس',
    'shooflive': 'شوف لايف', 'aloytv': 'AloyTV',
}
modules = {}

# CimaWbas uses Playwright. The package is optional at import time so the
# remaining sources still start if Playwright is not installed.
for key, filename in FILES.items():
    path = ROOT / filename
    if not path.exists():
        continue
    if key == 'cimawbas':
        # Patch only the imported in-memory module's optional import behavior.
        source = path.read_text(encoding='utf-8')
        source = source.replace('from playwright.sync_api import sync_playwright',
            'try:\n    from playwright.sync_api import sync_playwright\nexcept Exception:\n    sync_playwright = None')
        module = type(sys)(f'_source_{key}')
        module.__file__ = str(path)
        exec(compile(source, str(path), 'exec'), module.__dict__)
    else:
        spec = importlib.util.spec_from_file_location(f'_source_{key}', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    modules[key] = module

app = Flask(__name__)

HOME = r'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#090909"><title>AlameeereCinema</title><script src="https://cdn.jsdelivr.net/npm/hls.js@1.5.15/dist/hls.min.js"></script><style>
*{box-sizing:border-box}body{margin:0;background:#090909;color:#f5f5f5;font-family:Arial,sans-serif}header{padding:18px 5%;background:#111;border-bottom:1px solid #292929;position:sticky;top:0;z-index:5}h1{margin:0;color:#e50914;font-size:25px}header small{color:#aaa}.wrap{max-width:1200px;margin:auto;padding:18px}.filters{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:9px;margin-bottom:16px}select,input,button{border:1px solid #383838;border-radius:9px;padding:12px;background:#181818;color:white;font-size:15px}button{background:#e50914;border:0;font-weight:bold;cursor:pointer}.player{background:#000;border:1px solid #333;border-radius:12px;padding:10px;margin:12px 0 20px}video{width:100%;max-height:60vh;background:#000;border-radius:8px}.hint{color:#aaa;font-size:13px;margin:7px 2px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(145px,1fr));gap:13px}.card{background:#171717;border-radius:10px;overflow:hidden;cursor:pointer;border:1px solid #292929}.card img{width:100%;height:205px;object-fit:cover;background:#242424}.card .t{padding:9px;font-size:14px;line-height:1.5}.status{color:#aaa;padding:16px;text-align:center}.tag{font-size:11px;color:#e50914}.manual{display:flex;gap:8px;margin:12px 0}.manual input{flex:1;min-width:0}@media(max-width:500px){.card img{height:180px}}
</style></head><body><header><h1>AlameeereCinema</h1><small>مكتبة أفلام ومسلسلات من المصادر المتاحة</small></header><main class="wrap"><section class="filters"><select id="source"></select><select id="kind"><option value="movies">أفلام</option><option value="series">مسلسلات</option></select><select id="category"><option value="">كل الأقسام</option></select><input id="search" placeholder="ابحث عن فيلم أو مسلسل"><button onclick="loadItems()">بحث / عرض</button></section><section class="player"><video id="video" controls playsinline></video><div class="hint" id="playhint">اختر عملاً من القائمة لتشغيله. الجودة تعتمد على ما يقدمه المصدر نفسه.</div></section><div class="manual"><input id="manualurl" placeholder="للمصادر التي تعمل بالرابط: أدخل الرابط أو المعرّف هنا"><button onclick="manualResolve()">تشغيل الرابط</button></div><div id="status" class="status">جارٍ تجهيز المصادر…</div><section id="grid" class="grid"></section></main><script>
const $=id=>document.getElementById(id);let current=[];const api=(p)=>fetch(p).then(async r=>{let j=await r.json();if(!r.ok||j.error)throw Error(j.error||r.statusText);return j});
function val(x,keys){for(const k of keys){if(x&&x[k]!=null&&x[k]!=="")return x[k]}return ""}
function urlOf(x){return val(x,['realid','vid','id','url','link','slug','watch_url','permalink'])}
function titleOf(x){return val(x,['title','name','label'])||'بدون عنوان'}
function posterOf(x){return val(x,['poster','image','thumbnail','thumb','cover','featured_image'])}
async function init(){let s=await api('/api/sources');$('source').innerHTML=s.map(x=>`<option value="${x.id}">${x.name}</option>`).join('');$('source').onchange=loadCategories;$('kind').onchange=loadCategories;await loadCategories()}
async function loadCategories(){let source=$('source').value,kind=$('kind').value;$('category').innerHTML='<option value="">كل الأقسام</option>';try{let a=await api(`/api/${source}/categories?type=${kind}`);let arr=Array.isArray(a)?a:(a.categories||a.items||a.data||[]);$('category').innerHTML+=[...arr].map(c=>{let label=val(c,['label','name','title','slug'])||String(c);let v=val(c,['url','slug','id','value'])||label;return `<option value="${String(v).replaceAll('"','&quot;')}">${label}</option>`}).join('')}catch(e){}loadItems()}
async function loadItems(){let source=$('source').value,kind=$('kind').value,cat=$('category').value,q=$('search').value;$('status').textContent='جارٍ تحميل المحتوى…';$('grid').innerHTML='';try{let data=await api(`/api/${source}/list?type=${kind}&cat=${encodeURIComponent(cat)}&q=${encodeURIComponent(q)}&page=1`);let arr=Array.isArray(data)?data:(data.items||data.posts||data.results||data.data||[]);current=arr;$('status').textContent=arr.length?`تم العثور على ${arr.length} نتيجة`:'لا توجد نتائج من هذا المصدر حالياً';$('grid').innerHTML=arr.map((x,i)=>{let p=posterOf(x);return `<article class="card" onclick="choose(${i})">${p?`<img loading="lazy" src="${p}" onerror="this.style.display='none'">`:'<div style="height:205px;display:grid;place-items:center;color:#777">🎬</div>'}<div class="t">${titleOf(x)}<div class="tag">${$('source').selectedOptions[0].text}</div></div></article>`}).join('')}catch(e){$('status').textContent='تعذر تحميل هذا المصدر: '+e.message}}
async function choose(i){let item=current[i],source=$('source').value,id=urlOf(item);if(!id){$('playhint').textContent='هذا العنصر لا يحتوي على معرّف تشغيل.';return}await resolveItem(source,id,item)}
async function resolveItem(source,id,item){$('playhint').textContent='جارٍ استخراج رابط التشغيل…';try{let d=await api(`/api/${source}/resolve?url=${encodeURIComponent(id)}&id=${encodeURIComponent(id)}&slug=${encodeURIComponent(id)}`);let u=val(d,['url','hls','file','src']);if(!u&&d.sources?.length)u=val(d.sources[0],['url','file']);if(!u&&d.mp4?.length)u=d.mp4[0].url;if(!u&&d.sources?.[0]?.sources?.length)u=d.sources[0].sources[0].url;if(!u)throw Error(d.error||'لم يرجع المصدر رابط فيديو مباشر.');const v=$('video');if(window._hls){window._hls.destroy();window._hls=null}if(u.includes('.m3u8')&&window.Hls&&Hls.isSupported()){window._hls=new Hls({enableWorker:true});window._hls.loadSource(u);window._hls.attachMedia(v)}else{v.src=u}v.load();v.play().catch(()=>{});$('playhint').textContent=titleOf(item||{})+' — الجودة المتاحة يحددها المصدر.'}catch(e){$('playhint').textContent='تعذر التشغيل: '+e.message}}
function manualResolve(){let v=$('manualurl').value.trim();if(!v)return;resolveItem($('source').value,v,{title:'تشغيل رابط مباشر'})}
init().catch(e=>$('status').textContent=e.message);
</script></body></html>'''

@app.get('/')
def home(): return Response(HOME, mimetype='text/html; charset=utf-8')

@app.get('/api/sources')
def sources():
    return jsonify([{'id':k,'name':LABELS[k],'available':k in modules,'note':('يحتاج رابط/معرّف مباشر' if k=='aloytv' else '')} for k in FILES])

@app.get('/api/<source>/categories')
def categories(source):
    m = modules.get(source)
    if not m: return jsonify({'error':f'ملف المصدر غير موجود: {FILES.get(source, source)}'}),404
    kind=request.args.get('type','movies'); is_series=kind=='series'
    if source=='akwam':
        sec='series' if is_series else 'movies'; return jsonify(m.parse_categories(m.http_get(f'{m.BASE_URL}/{sec}'),sec))
    if source=='myseed': return jsonify(m.SERIES_CATEGORIES if is_series else m.MOVIE_CATEGORIES)
    if source=='shoffree': return jsonify(m.parse_categories('series' if is_series else 'movies'))
    if source=='wecima': return jsonify(m.api_get({'action':'categories'}))
    if source=='cimawbas': return jsonify([{'slug':'online-movies3','label':'أفلام أونلاين'}])
    if source=='shooflive': return jsonify([{'slug':'','label':'كل المحتوى'}])
    if source=='aloytv': return jsonify([])
    return jsonify([])

@app.get('/api/<source>/list')
def listing(source):
    m=modules.get(source)
    if not m:return jsonify({'error':f'ملف المصدر غير موجود: {FILES.get(source,source)}'}),404
    kind=request.args.get('type','movies'); series=kind=='series'; cat=request.args.get('cat',''); page=max(1,int(request.args.get('page','1'))); q=request.args.get('q','').strip()
    if source=='akwam':
        if q: return jsonify(m.parse_cards(m.http_get(f'{m.BASE_URL}/?s={__import__("urllib.parse").parse.quote(q)}')))
        base=cat.rstrip('/') if cat else f'{m.BASE_URL}/{"series" if series else "movies"}'
        return jsonify(m.parse_cards(m.http_get(base if page==1 else f'{base}/page/{page}/')))
    if source=='myseed': return jsonify(m.load_list(series,cat,page))
    if source=='shoffree':
        if q:
            raw=m.http_get(f'{m.BASE_URL}/?s={__import__("urllib.parse").parse.quote(q)}')
            return jsonify(m.parse_catalog_cards(raw,series))
        url=cat or f'{m.BASE_URL}/{"series" if series else "movies"}'
        raw=m.http_get(url if page==1 else f'{url.rstrip("/")}/page/{page}/')
        return jsonify(m.parse_catalog_cards(raw,series))
    if source=='wecima':
        params={'action':'posts','page':str(page),'per_page':'20','type':'all'}
        if q:params['search']=q
        elif cat:params['category']=cat
        data=m.api_get(params); posts=[m.normalize_post(p) for p in (data.get('posts') or [])]
        return jsonify({'items':posts,'total':data.get('total',len(posts)),'total_pages':data.get('total_pages',1)})
    if source=='cimawbas':
        items,pages=m.fetch_category(cat or 'online-movies3',page)
        return jsonify({'items':items,'total_pages':pages})
    if source=='shooflive': return jsonify(m.api_list('series' if series else 'movies',page=page,per_page=24,search=q,cat=cat))
    if source=='aloytv': return jsonify({'items':[],'message':'هذا السكربت مخصص لاستخراج رابط التشغيل فقط؛ أدخل معرّف المشاهدة في خانة الرابط.'})
    return jsonify([])

@app.get('/api/<source>/detail')
def detail(source):
    m=modules.get(source); url=request.args.get('url','')
    if not m:return jsonify({'error':'المصدر غير متاح'}),404
    if source in ('myseed','shoffree'): return jsonify(m.get_series_detail(url))
    if source=='akwam': return jsonify(m.get_series_episodes(url))
    if source=='wecima':
        pid=request.args.get('id',''); data=m.api_get({'action':'posts','id':pid}); arr=data.get('posts') or []
        post=m.normalize_post(arr[0]) if arr else {}; seasons=m.api_get({'action':'seasons','series_slug':post.get('series_slug')}) if post.get('series_slug') else []
        return jsonify({'post':post,'seasons':seasons if isinstance(seasons,list) else []})
    return jsonify({'error':'التفاصيل غير مدعومة لهذا المصدر'}),400

@app.get('/api/<source>/resolve')
def resolve(source):
    m=modules.get(source); url=request.args.get('url') or request.args.get('id') or request.args.get('slug') or ''
    if not m:return jsonify({'error':'المصدر غير متاح'}),404
    if source=='akwam': data=m.resolve_stream(url)
    elif source=='myseed': data=m.resolve_stream(url)
    elif source=='shoffree':
        # Source accepts its internal target ID, while catalog cards may expose a URL.
        target=url.rsplit('/',2)[-2] if url.startswith('http') else url
        data=m.resolve_sources(target)
    elif source=='wecima': data=m.api_get({'action':'stream','realid':request.args.get('id') or url})
    elif source=='cimawbas':
        vid=url.split('vid=')[-1].split('&')[0] if 'vid=' in url else url
        data=m.resolve_video(vid)
    elif source=='shooflive':
        kind=request.args.get('type','movies'); slug=url.rstrip('/').split('/')[-1]
        data=m.resolve_content(kind,slug)
    elif source=='aloytv':
        slug=url.rstrip('/').split('/')[-1] if url.startswith('http') else url
        data=m.resolve_stream(slug)
    else:data={'error':'لا يوجد محلل لهذا المصدر'}
    return jsonify(data)

@app.get('/health')
def health(): return jsonify({'ok':True,'loaded_sources':list(modules.keys())})

if __name__=='__main__':
    app.run(host='0.0.0.0',port=int(os.environ.get('PORT','10000')))
