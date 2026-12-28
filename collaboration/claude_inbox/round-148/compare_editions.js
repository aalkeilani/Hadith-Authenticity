// Compares our units with an independent digital edition (fawazahmed0/hadith-api, Unlicense). In memory only.
const ED={bukhari:'bukhari',muslim:'muslim',abudawud:'abudawud',tirmidhi:'tirmidhi',nasai:'nasai',ibnmajah:'ibnmajah',muwatta:'malik'};
const N=t=>(t||'').replace(/[\u0610-\u061a\u064b-\u065f\u0670\u0640\u06d6-\u06ed]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/ؤ/g,'و').replace(/ئ/g,'ي').replace(/ﷺ/g,' صلي الله عليه وسلم ').replace(/[^\u0621-\u064a]+/g,' ').trim();
const LINK=new Set('حدثنا حدثني حدثناه حدثنيه اخبرنا اخبرني اخبره اخبرهم اخبرته انبانا انباني نا انا ثنا عن قال قالا قالوا قالت يقول ان انه انها سمع سمعت سمعه سمعنا و وحدثنا وحدثني واخبرنا واخبرني يعني وهو هو كان كلهم كلاهما جميعا ح يحدث حدث حدثه حدثهم حدثته ذكر قراءه عليه وانا اسمع في حديثه رضي الله عنه عنها عنهما عنهم واللفظ له كلاهما وقال فقال اخر الاخران'.split(' '));
async function ref(b){const r=await fetch('https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-'+ED[b]+'.min.json');if(!r.ok)throw r.status;const j=await r.json();return j.hadiths.map(h=>({n:h.hadithnumber,a:h.arabicnumber,g:(h.grades||[]).length,t:N(h.text)}))}
const sh=(w,k)=>{const o=new Set();for(let i=0;i+k<=w.length;i++)o.add(w.slice(i,i+k).join(' '));return o};
async function run(b){const [R,U]=await Promise.all([ref(b),fetch(b+'.json').then(r=>r.json())]);const idx=new Map();
 R.forEach((h,i)=>{h.w=h.t.split(' ');h.s=sh(h.w,4);h.s.forEach(x=>{let l=idx.get(x);if(!l)idx.set(x,l=[]);l.push(i)})});const out=[];
 for(const [i,n,body,ch,f] of U){const w=N(body).split(' '),s=sh(w,4),c=new Map();s.forEach(x=>{const l=idx.get(x);if(l&&l.length<=12)l.forEach(k=>c.set(k,(c.get(k)||0)+1/l.length))});
  const top=[...c].sort((p,q)=>q[1]-p[1]).slice(0,6).map(([k])=>{let m=0;s.forEach(x=>{if(R[k].s.has(x))m++});return[k,m/s.size,m/Math.max(1,R[k].s.size)]}).sort((p,q)=>(q[1]+q[2])-(p[1]+p[2]))[0];
  const o={b,i,n,ch,f,ours:N(body)};if(!top||top[1]+top[2]<0.7){o.st='unmatched';if(top)o.best=[R[top[0]].n,top[1],top[2]];out.push(o);continue}
  const h=R[top[0]];o.r=h.n;o.co=top[1];o.cr=top[2];o.theirs=h.t;const T=' '+h.t+' ';o.miss=[];o.gap=[];
  for(const x of ch){let p=0,prev=-1;for(const nm of x){const q=N(nm);let k=T.indexOf(' '+q+' ',p);if(k<0){o.miss.push(nm);prev=-1;continue}
    if(prev>=0){const g=T.slice(prev,k).trim().split(' ').filter(z=>z&&!LINK.has(z));if(g.length)o.gap.push(g.join(' ').slice(0,120))}p=prev=k+q.length+1}}
  o.st=!ch.length?'no chain':o.miss.length?'name absent':o.gap.length?'words between':'chain agrees';out.push(o)}
 return{b,ref:R.length,units:U.length,out}}
const Q={};async function all(){for(const b in ED){try{Q[b]=await run(b)}catch(e){Q[b]={b,err:String(e)}}}return Object.values(Q).map(q=>{if(q.err)return q;const c={};q.out.forEach(o=>c[o.st]=(c[o.st]||0)+1);const m=q.out.filter(o=>o.st!='unmatched');const hit=new Set(m.map(o=>o.r));return{b:q.b,ref:q.ref,units:q.units,...c,theirs_unused:q.ref-hit.size,ours_longer:m.filter(o=>o.co<.7).length,ours_shorter:m.filter(o=>o.cr<.7).length}})}