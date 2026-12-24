const $=(s,e=document)=>e.querySelector(s),$$=(s,e=document)=>[...e.querySelectorAll(s)];
const inr=n=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n||0);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function api(url,method='GET',body){
  const r=await fetch(url,{method,headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});
  if(r.status===401){location='/login';throw new Error('login')}
  const d=await r.json().catch(()=>({}));
  if(!r.ok){toast(d.error||'Something went wrong','error');throw new Error(d.error)}
  return d;
}
function toast(msg,type='info'){const t=document.createElement('div');t.className='toast '+type;t.textContent=msg;$('#toasts').append(t);setTimeout(()=>{t.style.opacity=0;setTimeout(()=>t.remove(),300)},3200)}
const openModal=id=>$('#'+id).classList.add('open'),closeModal=id=>$('#'+id).classList.remove('open');
document.addEventListener('click',e=>{if(e.target.classList.contains('modal'))e.target.classList.remove('open')});
function countUp(el,to,fmt=inr){let s=null;const f=t=>{s??=t;const p=Math.min((t-s)/700,1);el.textContent=fmt(to*(1-Math.pow(1-p,3)));if(p<1)requestAnimationFrame(f)};requestAnimationFrame(f)}
function setTheme(t){document.documentElement.dataset.theme=t;localStorage.theme=t;const b=$('#themeBtn');if(b)b.textContent=t==='dark'?'☀️':'🌙'}
setTheme(localStorage.theme||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light'));
document.addEventListener('DOMContentLoaded',()=>{
  setTheme(document.documentElement.dataset.theme);
  $('#themeBtn')?.addEventListener('click',()=>setTheme(document.documentElement.dataset.theme==='dark'?'light':'dark'));
  $('#menuBtn')?.addEventListener('click',()=>$('.side').classList.toggle('open'));
  $('#gsearch')?.addEventListener('keydown',e=>{if(e.key==='Enter')location='/inventory?q='+encodeURIComponent(e.target.value)});
  if($('#alertCount'))api('/api/low-stock').then(d=>{const b=$('#alertCount');if(b){b.textContent=d.count;b.style.display=d.count?'inline-block':'none'}}).catch(()=>{});
});

if(typeof Chart!=='undefined'){const d=Chart.defaults;d.font.family='Inter,system-ui';d.color='#8b88b0';d.borderColor='rgba(130,125,180,.12)';d.plugins.legend.labels.usePointStyle=true;d.plugins.tooltip.backgroundColor='#14122b';d.plugins.tooltip.padding=12;d.plugins.tooltip.cornerRadius=10;d.animation.duration=1100;d.animation.easing='easeOutQuart';d.elements.point.radius=0;d.elements.point.hoverRadius=6}
function grad(c,a='rgba(109,74,255,.45)'){const g=c.getContext('2d').createLinearGradient(0,0,0,300);g.addColorStop(0,a);g.addColorStop(1,'rgba(109,74,255,0)');return g}
