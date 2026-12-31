#!/usr/bin/env python3
"""Carpe Facta site builder. python3 build.py RECORDS_DIR OUT_DIR   (records = <PMC>.json, results.json optional)"""
import json,sys,os,re,glob,html,datetime
R,O=sys.argv[1],sys.argv[2]; E=lambda s:html.escape(str(s if s is not None else ''),quote=True)
SITE='https://carpefacta.org'; MCP='https://mcp.carpefacta.org/mcp'
TOP={'arfid':'ARFID','pica':'Pica','animal-pica-model':'Pica in lab animals (nausea model)','older-feeding-diagnosis':'Older feeding diagnoses','autism':'Autism','crohns':"Crohn's disease",'ulcerative-colitis':'Ulcerative colitis','ibd-not-separated':'IBD (not separated)','other-eating-disorder':'Other eating disorders','iron-deficiency':'Iron deficiency','pregnancy':'Pregnancy','intellectual-disability':'Intellectual disability','sickle-cell':'Sickle cell disease','other':'Other'}
KIND=[('finding','What the study found'),('case','What was seen in the patient or patients'),('interpretation','What the authors think it means'),('recommendation','What the authors recommend'),('limitation','Weaknesses the authors state'),('cited','Facts repeated from other papers')]
BODY=re.compile(r'\b(kg|kcal|BMI|calorie|calories|body mass|kJ)\b',re.I)
P=[]
for f in sorted(glob.glob(R+'/PMC*.json')):
    if 'review' in f: continue
    P.append(json.load(open(f,encoding='utf-8')))
P.sort(key=lambda d:(-int(str(d['paper'].get('year') or 0)[:4]),d['paper']['title']))
RES=json.load(open(R+'/results.json')) if os.path.exists(R+'/results.json') else None
for d in ('papers','data/papers'): os.makedirs(O+'/'+d,exist_ok=True)
CSS='''*{box-sizing:border-box}:root{--bg:#fbfcfc;--ink:#17211f;--mute:#55645f;--line:#d6dfdc;--card:#fff;--acc:#0b6b5b;--soft:#e6f1ee;--warn:#8a4b00;--warnbg:#fdf1df}
@media(prefers-color-scheme:dark){:root{--bg:#101615;--ink:#e6edeb;--mute:#9db0aa;--line:#2b3835;--card:#17201e;--acc:#6fd0bc;--soft:#1b2c28;--warn:#f0c287;--warnbg:#2e2414}}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}main,header .in,footer .in{max-width:46rem;margin:0 auto;padding:0 1.1rem}
header{border-bottom:1px solid var(--line)}header .in{display:flex;flex-wrap:wrap;gap:.3rem 1.1rem;align-items:baseline;padding-top:.8rem;padding-bottom:.8rem}.brand{font:700 1.25rem Georgia,serif;color:var(--ink);text-decoration:none;margin-right:auto}
nav a{margin-right:1rem}nav a:last-child{margin-right:0}a{color:var(--acc)}h1{font:700 2rem/1.2 Georgia,serif;margin:1.6rem 0 .6rem;text-wrap:balance}h2{font:700 1.3rem/1.3 Georgia,serif;margin:2.2rem 0 .5rem}h3{font-size:1rem;margin:1.2rem 0 .3rem}
.lead{font-size:1.12rem}.note{background:var(--warnbg);color:var(--warn);border-radius:10px;padding:.7rem 1rem;margin:1rem 0}.mute{color:var(--mute)}small{color:var(--mute)}
input[type=search],select{font:inherit;width:100%;padding:.65rem .8rem;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink)}.row{display:grid;grid-template-columns:1fr 1fr;gap:.6rem;margin:.6rem 0}
.claim{border-top:1px solid var(--line);padding:.9rem 0;scroll-margin-top:1rem}.claim p{margin:0 0 .35rem}.claim:target{background:var(--soft);padding-left:.8rem;padding-right:.8rem;border-radius:10px}blockquote{margin:.4rem 0;padding:.1rem 0 .1rem .9rem;border-left:3px solid var(--acc);color:var(--mute)}
.held{font-style:italic;color:var(--mute)}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.92rem}td,th{text-align:left;padding:.35rem .6rem .35rem 0;border-bottom:1px solid var(--line);vertical-align:top}dl{display:grid;grid-template-columns:9rem 1fr;gap:.35rem .8rem;margin:.8rem 0}dt{color:var(--mute)}dd{margin:0}
.paper{border-top:1px solid var(--line);padding:.7rem 0}.paper a{font-weight:600}code{background:var(--soft);padding:.1rem .35rem;border-radius:5px;overflow-wrap:anywhere}footer{border-top:1px solid var(--line);margin-top:3rem;color:var(--mute);font-size:.92rem}footer .in{padding-top:1rem;padding-bottom:2rem}
@media(max-width:560px){dl{grid-template-columns:1fr;gap:0}dd{margin-bottom:.5rem}.row{grid-template-columns:1fr}h1{font-size:1.6rem}}'''
def page(path,title,body,desc=''):
    up='../' if '/' in path else ''
    t=E(title)+(' | Carpe Facta' if title!='Carpe Facta' else '')
    open(O+'/'+path,'w',encoding='utf-8').write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{SITE}/{'' if path=='index.html' else path}"><link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230b6b5b'/%3E%3Ctext x='16' y='22' font-family='Georgia' font-size='16' font-weight='700' text-anchor='middle' fill='white'%3Ecf%3C/text%3E%3C/svg%3E"><link rel="stylesheet" href="{up}style.css"></head><body><header><div class="in"><a class="brand" href="{up or './'}">Carpe Facta</a><nav><a href="{up or './'}#papers">Papers</a><a href="{up}about.html">How it works</a><a href="{up}ai.html">Use with AI</a></nav></div></header><main>{body}</main><footer><div class="in">Carpe Facta collects what medical papers claim. It does not give medical advice, and it does not decide who is right. For your own care, talk to a clinician. Independent, nonprofit and open source; not connected with any journal or publisher.<br>Records are free to reuse with credit under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Quotes belong to the papers they come from.</div></footer></body></html>''')
def short(x): return re.sub(r'\s+',' ',str(x or '')).strip().rstrip('.')
N=lambda n,w:f'{n:,} {w}'+('' if n==1 else 's')
idx=[];sens=[];meta=[];cnt={}
for d in P:
    p=d['paper'];pid=p['pmcid'];C=d['claims']
    for c in C:   # belt and braces: hold back body numbers the readers did not flag
        x=c['statement']+' '+c['quote']
        if not c.get('sensitive') and BODY.search(x) and re.search(r'\d',x) and p['subjects']!='animal': c['sensitive']=True; c['sensitive_by']='builder'
    for c in C:
        rec=dict(i=c['id'],p=pid,k=c['kind'],t=c.get('topics',[]),s=c['statement'])
        (sens if c.get('sensitive') else idx).append(rec)
        for z in c.get('topics',[]): cnt[z]=cnt.get(z,0)+1
    meta.append(dict(pmcid=pid,pmid=p.get('pmid'),doi=p.get('doi'),title=short(p['title']),year=str(p.get('year')),journal=p.get('journal'),study_type=p['study_type'],subjects=p['subjects'],version=p.get('version'),coverage=p['coverage'],topics=p['topics'],claims=len(C),held_back=sum(1 for c in C if c.get('sensitive')),url=f'{SITE}/papers/{pid}.html',data=f'{SITE}/data/papers/{pid}.json'))
    json.dump(d,open(f'{O}/data/papers/{pid}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    b=[f"<h1>{E(short(p['title']))}</h1><p class='mute'>{E(p.get('journal'))}, {E(p.get('year'))}. <a href='https://pmc.ncbi.nlm.nih.gov/articles/{pid}/'>Read the paper</a>"+(f" or <a href='https://doi.org/{E(p['doi'])}'>go to the journal</a>" if p.get('doi') else '')+'.</p>']
    if p.get('version') in('preprint','correction'): b.append(f"<p class='note'>This is a {p['version']}"+(', so it had not been through peer review.' if p['version']=='preprint' else ' to another paper.')+'</p>')
    if p['subjects']=='animal': b.append("<p class='note'>This is a study of lab animals. Its results do not say what happens in people.</p>")
    b.append('<dl>'+''.join(f'<dt>{a}</dt><dd>{E(v)}</dd>' for a,v in [('Study type',p['study_type'].replace('-',' ')),('Topics',', '.join(TOP.get(t,t) for t in p['topics'])),('Diagnosis names used',p.get('terms_used')),('Funding',p.get('funding')),('Conflicts stated',p.get('conflicts')),('What we read',{'full-text':'The full paper'}.get(p['coverage'],p['coverage']))])+'</dl>')
    G=[g for g in d.get('groups',[])]
    if G: b.append("<h2>Who was studied</h2><div class='scroll'><table><tr><th>Group</th><th>Number</th><th>Age</th><th>How they were identified</th></tr>"+''.join(f"<tr><td>{E(g.get('label'))}</td><td>{E(g.get('n'))}</td><td>{E(g.get('age'))}</td><td>{E(g.get('how_identified'))}</td></tr>" for g in G)+'</table></div>')
    for k,h in KIND:
        L=[c for c in C if c['kind']==k]
        if not L: continue
        b.append(f'<h2>{h}</h2>')
        for c in L:
            b.append(f"<div class='claim' id='{c['id']}'>")
            if c.get('sensitive'): b.append(f"<p class='held'>Not shown here: this claim gives specific weights, intake amounts or weight-control behaviors. It is marked as sensitive in the <a href='../data/papers/{pid}.json'>data file</a> ({c['id']}).</p>")
            else:
                b.append(f"<p>{E(c['statement'])}</p><blockquote>{E(c['quote'])}</blockquote>")
                if c.get('cites'): b.append(f"<small>From: {E(c['cites'])}</small><br>")
                b.append(f"<small><a href='#{c['id']}'>{c['id']}</a></small>")
            b.append('</div>')
    CI=p.get('conflicts_inside') or []
    show=[x for x in CI if not BODY.search(x['note'])]
    if show: b.append("<h2>Where the paper disagrees with itself</h2><p class='mute'>Both versions are given. We don't pick one.</p><ul>"+''.join(f"<li>{E(x['note'])}</li>" for x in show)+'</ul>')
    b.append(f"<p><a href='../data/papers/{pid}.json'>Get this record as data</a></p>")
    page(f'papers/{pid}.html',short(p['title']),''.join(b),f"What this paper claims, with the exact words: {short(p['title'])}")
J=lambda f,o:json.dump(o,open(f'{O}/data/{f}','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
now=datetime.date.today().isoformat(); nc=len(idx)+len(sens)
J('papers.json',dict(built=now,status='early test',license='CC-BY-4.0 (records; quotes keep the license of their paper)',papers=meta)); J('search.json',idx); J('search-sensitive.json',sens)
status=f"<p class='note'><b>Early test.</b> {len(P)} papers so far, out of the thousands on these topics. Each was read by AI three times, and not by a medical expert. Check the paper before relying on anything here.</p>"
opts=''.join(f"<option value='{t}'>{E(TOP.get(t,t))} ({n})</option>" for t,n in sorted(cnt.items(),key=lambda x:-x[1]) if t!='other')
lst=''.join(f"<div class='paper' data-t='{' '.join(m['topics'])}'><a href='papers/{m['pmcid']}.html'>{E(m['title'])}</a><br><small>{E(m['journal'])}, {m['year']} &middot; {E(m['study_type'].replace('-',' '))}{' &middot; lab animals' if m['subjects']=='animal' else ''}{' &middot; preprint' if m['version']=='preprint' else ''} &middot; {N(m['claims'],'claim')}</small></div>" for m in meta)
page('index.html','Carpe Facta',f'''<h1>Medical research, claim by claim</h1><p class="lead">Carpe Facta means "seize the facts". It takes medical papers apart into single claims and ties each one to the exact words in the paper, so you can see who said what and check it yourself.</p>{status}
<h2>Search {len(idx):,} claims</h2><input type="search" id="q" placeholder="Try: iron deficiency, choking, mirtazapine" aria-label="Search claims"><div class="row"><select id="t" aria-label="Topic"><option value="">Every topic</option>{opts}</select><select id="k" aria-label="Kind of claim"><option value="">Every kind of claim</option><option value="finding">Study findings</option><option value="case">Single patients</option><option value="interpretation">What authors think</option><option value="recommendation">What authors recommend</option><option value="limitation">Weaknesses stated</option><option value="cited">Repeated from other papers</option></select></div><p id="n" class="mute" aria-live="polite"></p><div id="out"></div>
<h2 id="papers">All {len(P)} papers</h2>{lst}<script src="search.js"></script>''','What medical papers claim about ARFID, pica and related feeding problems, each claim tied to the exact words in the paper.')
open(O+'/search.js','w').write('''(()=>{const $=i=>document.getElementById(i),K={finding:"Study finding",case:"Seen in a patient",interpretation:"What the authors think",recommendation:"Authors recommend",limitation:"Stated weakness",cited:"Repeated from another paper"};let D=null,M={},lim=25;
const w=s=>s.toLowerCase().normalize("NFKD").replace(/[^a-z0-9. ]+/g," ");
async function load(){if(D)return;$("n").textContent="Loading...";const [a,b]=await Promise.all(["data/search.json","data/papers.json"].map(u=>fetch(u).then(r=>{if(!r.ok)throw 0;return r.json()})));b.papers.forEach(p=>M[p.pmcid]=p);a.forEach(c=>c.w=w(c.s+" "+M[c.p].title));D=a}
async function go(){const q=w($("q").value).split(" ").filter(Boolean),t=$("t").value,k=$("k").value,o=$("out");o.textContent="";if(!q.length&&!t&&!k){$("n").textContent="";return}
try{await load()}catch(e){$("n").textContent="The claims didn't load. Reload the page to try again.";return}
const r=D.filter(c=>q.every(x=>c.w.includes(x))&&(!t||c.t.includes(t))&&(!k||c.k===k));$("n").textContent=r.length?r.length+(r.length===1?" claim":" claims"):"No claims match. Try fewer or different words.";
r.slice(0,lim).forEach(c=>{const m=M[c.p],d=document.createElement("div");d.className="claim";const p=document.createElement("p");p.textContent=c.s;const s=document.createElement("small"),a=document.createElement("a");a.href="papers/"+c.p+".html#"+c.i;a.textContent="See the exact words";s.append(K[c.k]+(m.subjects==="animal"?", lab animals":"")+". "+m.journal+", "+m.year+". ",a);d.append(p,s);o.append(d)});
if(r.length>lim){const b=document.createElement("button");b.textContent="Show more";b.style.cssText="font:inherit;padding:.6rem 1rem;border-radius:10px;border:1px solid var(--line);background:var(--soft);color:var(--ink)";b.onclick=()=>{lim+=50;go()};o.append(b)}}
let h;$("q").oninput=()=>{lim=25;clearTimeout(h);h=setTimeout(go,180)};$("t").onchange=$("k").onchange=()=>{lim=25;go()};if($("q").value||$("t").value||$("k").value)go()})();
''')
res=''
if RES: res=RES['html']
page('about.html','How it works',f'''<h1>How it works</h1>{status}<h2>What a claim is</h2><p>A claim is one thing a paper says: a result, something seen in a patient, what the authors think it means, or a weakness they admit. Each one carries the paper's exact words and says who was studied.</p>
<h2>The rules</h2><ul><li>Say no more than the paper says. "Linked to" is never turned into "causes".</li><li>Keep the paper's own caution: may, might, suggests, screened positive.</li><li>Results showing no difference count as much as the others.</li><li>Keep the diagnosis name the paper used, even if it is out of date.</li><li>Lab animal results are always marked.</li><li>When a paper disagrees with itself, show both versions.</li></ul>
<h2>How papers are checked</h2><ol><li>Two AI readers each write a record of the paper without seeing the other's.</li><li>A program checks that every quote is in the paper and every number is in the source text.</li><li>A third, stronger AI reader reads the paper, settles the differences and writes the final record.</li></ol><p>No medical expert has reviewed these records yet.</p>{res}
<h2>What is held back</h2><p>Some claims give exact weights, food intake amounts or weight-control behaviors. These can be harmful to someone with an eating disorder, so the pages say a claim exists without showing it. Researchers can find them in the data files.</p>
<h2>Which papers</h2><p>These {len(P)} papers are all free to read. They were picked to test hard cases, such as a paper with a later correction, a preprint and its published version, and a lab animal study. They are not a complete or balanced picture of the research.</p><p>The full record format is on <a href="https://github.com/carpefacta/carpefacta.github.io">GitHub</a>.</p>''','How Carpe Facta records and checks what medical papers claim.')
page('ai.html','Use with AI',f'''<h1>Use Carpe Facta with an AI assistant</h1>{status}<p>AI assistants that support MCP can search these claims directly and link you to the exact words. It is free, needs no account and can only read.</p><h2>Add it to Claude</h2><ol><li>Open Settings, then Connectors.</li><li>Choose to add a custom connector.</li><li>Paste this address: <code>{MCP}</code></li></ol><h2>What you can ask</h2><ul><li>What do studies say about how often autism and ARFID occur together?</li><li>Which papers link pica with iron deficiency, and who did they study?</li><li>What weaknesses do the authors of the mirtazapine study admit?</li></ul><h2>Plain data</h2><ul><li><a href="data/papers.json">papers.json</a>: every paper</li><li><a href="data/search.json">search.json</a>: every claim shown on this site</li><li><code>data/papers/PMC....json</code>: one full record per paper</li></ul>''','Connect Carpe Facta to an AI assistant with MCP, or download the data.')
open(O+'/style.css','w').write(CSS); open(O+'/CNAME','w').write('carpefacta.org\n'); open(O+'/.nojekyll','w').close()
open(O+'/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
open(O+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{SITE}/{u}</loc></url>' for u in ['','about.html','ai.html']+[f"papers/{m['pmcid']}.html" for m in meta])+'</urlset>')
open(O+'/llms.txt','w').write(f'# Carpe Facta\n\n> What medical papers claim, one claim at a time, each tied to the exact words. Early test: {len(P)} papers on ARFID, pica and related feeding problems, read by AI, not expert-reviewed. Not medical advice.\n\n- MCP (read-only, no sign-in): {MCP}\n- License: CC BY 4.0 for the records; quotes keep the license of their paper\n- Papers: {SITE}/data/papers.json\n- Claims: {SITE}/data/search.json\n- One record: {SITE}/data/papers/PMC11603679.json\n')
page('404.html','Page not found','<h1>Page not found</h1><p>That page isn\'t here. <a href="/">Go to the front page</a> to search the claims.</p>')
print(len(P),'papers',nc,'claims',len(sens),'held back')
