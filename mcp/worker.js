// Carpe Facta MCP server: read-only, stateless Streamable HTTP. Data comes from the static site.
const BASE='https://carpefacta.org',TTL=600,PV=['2025-11-25','2025-06-18','2025-03-26','2024-11-05'];
const NOTE='Early test: AI-read, not reviewed by a medical expert. These are claims made by papers, not medical advice. Say who was studied, keep hedges, and link the paper.';
const mem={};
async function get(p){const n=Date.now();if(mem[p]&&n-mem[p].t<TTL*1000)return mem[p].d;const r=await fetch(BASE+p,{cf:{cacheTtl:TTL,cacheEverything:true}});if(!r.ok){if(r.status===404)return null;throw new Error('data '+r.status)}const d=await r.json();if(!p.startsWith('/data/papers/'))mem[p]={t:n,d};return d}
const TOPICS=['arfid','pica','animal-pica-model','older-feeding-diagnosis','autism','crohns','ulcerative-colitis','ibd-not-separated','other-eating-disorder','iron-deficiency','pregnancy','intellectual-disability','sickle-cell','other'],KINDS=['finding','case','interpretation','recommendation','limitation','cited'];
const ro={readOnlyHint:true,destructiveHint:false,openWorldHint:false};
const TOOLS=[
{name:'search_claims',title:'Search claims',annotations:ro,description:'Search single claims from medical papers on ARFID, pica and related feeding problems. Every word must match the claim or its paper title, so use few words. Returns claim ids, who made them and links. Use get_paper for exact quotes, groups studied and numbers.',inputSchema:{type:'object',properties:{query:{type:'string',description:'A few key words. May be empty if topic or kind is given.'},topic:{type:'string',enum:TOPICS},kind:{type:'string',enum:KINDS,description:'finding = measured by this paper; cited = repeated from another paper'},subjects:{type:'string',enum:['human','animal']},limit:{type:'integer',minimum:1,maximum:50,default:15},offset:{type:'integer',minimum:0,default:0},include_sensitive:{type:'boolean',default:false,description:'Also return claims with specific weights, intake amounts or weight-control behaviors. Only for research use; never when the person may have an eating disorder.'}}}},
{name:'get_paper',title:'Get one paper',annotations:ro,description:'One full record: study type, funding, who was studied, every claim with the exact quote and printed numbers, and places the paper disagrees with itself.',inputSchema:{type:'object',properties:{pmcid:{type:'string',description:'For example PMC11603679'},kind:{type:'string',enum:KINDS},include_sensitive:{type:'boolean',default:false}},required:['pmcid']}},
{name:'list_papers',title:'List papers',annotations:ro,description:'The papers in the library, optionally by topic. Shows coverage: this is a small test set, not all the research.',inputSchema:{type:'object',properties:{topic:{type:'string',enum:TOPICS}}}}];
const w=s=>s.toLowerCase().normalize('NFKD').replace(/[^a-z0-9. ]+/g,' ');
async function call(name,a){
 const L=(await get('/data/papers.json')).papers,M=Object.fromEntries(L.map(p=>[p.pmcid,p]));
 const cov=`${L.length} papers in the library (early test). A missing result does not mean no research exists.`;
 if(name==='list_papers'){const r=L.filter(p=>!a.topic||p.topics.includes(a.topic));return{coverage:cov,count:r.length,papers:r}}
 if(name==='search_claims'){let D=await get('/data/search.json');if(a.include_sensitive===true)D=D.concat((await get('/data/search-sensitive.json')).map(c=>({...c,x:1})));
  const q=w(String(a.query||'').slice(0,200)).split(' ').filter(Boolean);if(!q.length&&!a.topic&&!a.kind)throw new RangeError('Give a query, a topic or a kind.');
  const r=D.filter(c=>{const m=M[c.p];if(!m||(a.topic&&!c.t.includes(a.topic))||(a.kind&&c.k!==a.kind)||(a.subjects&&m.subjects!==a.subjects))return false;const s=c.w||(c.w=w(c.s+' '+m.title));return q.every(x=>s.includes(x))});
  const o=Math.max(0,a.offset|0),n=Math.min(50,Math.max(1,a.limit|0||15));
  return{note:NOTE,coverage:cov,total:r.length,offset:o,claims:r.slice(o,o+n).map(c=>{const m=M[c.p];return{claim:c.s,kind:c.k,id:c.p+'#'+c.i,paper:m.title,year:m.year,journal:m.journal,study_type:m.study_type,subjects:m.subjects,...(m.version&&m.version!=='published'?{version:m.version}:{}),...(c.x?{sensitive:true}:{}),url:m.url+'#'+c.i}})}}
 if(name==='get_paper'){const id=String(a.pmcid||'').toUpperCase().trim();if(!/^PMC\d{4,9}$/.test(id))throw new RangeError('pmcid looks like PMC11603679.');const d=M[id]&&await get('/data/papers/'+id+'.json');if(!d)throw new RangeError(id+' is not in the library. '+cov);
  const all=d.claims.filter(c=>!a.kind||c.kind===a.kind),C=all.filter(c=>a.include_sensitive===true||!c.sensitive);const p={...d.paper};if(a.include_sensitive!==true&&p.conflicts_inside)p.conflicts_inside=p.conflicts_inside.filter(x=>!/\b(kg|kcal|BMI|calories?)\b/i.test(x.note));
  return{note:NOTE,url:M[id].url,paper:p,groups:d.groups,held_back:all.length-C.length,claims:C.map(({from,block,more_blocks,sensitive_by,...c})=>c)}}
 throw new RangeError('Unknown tool '+name)}
const H={'access-control-allow-origin':'*','access-control-allow-methods':'GET, POST, OPTIONS','access-control-allow-headers':'Content-Type, Accept, Mcp-Session-Id, Mcp-Protocol-Version, Last-Event-ID','cache-control':'no-store'};
const J=(o,s=200)=>new Response(JSON.stringify(o),{status:s,headers:{...H,'content-type':'application/json; charset=utf-8'}});
async function rpc(m){
 const id=m&&m.id,ok=r=>({jsonrpc:'2.0',id,result:r}),er=(c,t)=>({jsonrpc:'2.0',id:id??null,error:{code:c,message:t}});
 if(!m||m.jsonrpc!=='2.0'||typeof m.method!=='string')return er(-32600,'Invalid request');
 if(id===undefined)return null;
 if(m.method==='initialize'){const v=m.params&&m.params.protocolVersion;return ok({protocolVersion:PV.includes(v)?v:PV[1],capabilities:{tools:{}},serverInfo:{name:'carpe-facta',title:'Carpe Facta',version:'0.1.0',websiteUrl:BASE},instructions:'Carpe Facta holds what medical papers claim, one claim at a time, tied to exact quotes. '+NOTE+' Do not treat a cited claim as that paper\'s own result, and never present an animal result as a human one.'})}
 if(m.method==='ping')return ok({});
 if(m.method==='tools/list')return ok({tools:TOOLS});
 if(m.method==='tools/call'){const n=m.params&&m.params.name;if(!TOOLS.some(t=>t.name===n))return er(-32602,'Unknown tool');try{const r=await call(n,(m.params.arguments)||{});return ok({content:[{type:'text',text:JSON.stringify(r)}],structuredContent:r})}catch(e){return ok({isError:true,content:[{type:'text',text:e instanceof RangeError?e.message:'The library data could not be read. Try again in a minute.'}]})}}
 return er(-32601,'Method not found')}
export default{async fetch(q){const u=new URL(q.url);
 if(u.hostname==='carpefacta.com'||u.hostname==='www.carpefacta.com')return Response.redirect(BASE+u.pathname+u.search,301);
 if(q.method==='OPTIONS')return new Response(null,{status:204,headers:H});
 if(u.pathname==='/')return Response.redirect(BASE+'/ai.html',302);
 if(u.pathname!=='/mcp')return J({error:'Not found. The MCP address is /mcp'},404);
 if(q.method!=='POST')return new Response('Use POST',{status:405,headers:{...H,allow:'POST, OPTIONS'}});
 if(+(q.headers.get('content-length')||0)>65536)return J({jsonrpc:'2.0',id:null,error:{code:-32600,message:'Too large'}},413);
 let b;try{b=await q.json()}catch{return J({jsonrpc:'2.0',id:null,error:{code:-32700,message:'Parse error'}},400)}
 if(Array.isArray(b)){const r=(await Promise.all(b.slice(0,10).map(rpc))).filter(Boolean);return r.length?J(r):new Response(null,{status:202,headers:H})}
 const r=await rpc(b);return r?J(r):new Response(null,{status:202,headers:H})}};
