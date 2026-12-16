"""Página do ARA 269: roxo profundo + lima neon, cartões de projeto e trilhas."""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 269 · Jovens em Rede</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:#f4f0ff;
background:radial-gradient(900px 500px at 85% -10%,#4c1d95 0,transparent 60%),
radial-gradient(700px 420px at -10% 110%,#365314 0,transparent 55%),#150a2e;min-height:100vh}
header{display:flex;align-items:center;gap:14px;padding:22px 32px;flex-wrap:wrap}
.logo{width:52px;height:52px;border-radius:16px;background:linear-gradient(135deg,#8b5cf6,#b6f09c);
display:grid;place-items:center;font-weight:900;color:#1c0b3d;font-size:20px}
h1{margin:0;font-size:28px}h1 span{color:#b6f09c}
.sub{color:#b9a8e8;margin:2px 0 0}
.pills{margin-left:auto;display:flex;gap:8px;flex-wrap:wrap}
.pill{border:1px solid #6d4fc2;background:rgba(139,92,246,.14);color:#e9e2ff;
padding:8px 16px;border-radius:999px;cursor:pointer;font-size:14px}
.pill.on{background:#b6f09c;color:#1c0b3d;font-weight:700;border-color:#b6f09c}
main{padding:6px 32px 40px;max-width:1180px;margin:auto}
.heroi{display:grid;grid-template-columns:1.2fr .8fr;gap:18px;margin:14px 0 22px}
@media(max-width:760px){.heroi{grid-template-columns:1fr}}
.vidro{background:rgba(255,255,255,.06);border:1px solid rgba(182,240,156,.25);
border-radius:24px;padding:24px;backdrop-filter:blur(8px)}
.numero{font-size:76px;font-weight:900;line-height:1;color:#b6f09c}
.rotulo{color:#b9a8e8;text-transform:uppercase;letter-spacing:.12em;font-size:12px}
.kpis{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.kpi b{font-size:34px;display:block}
h2{margin:26px 0 12px;font-size:20px}
.grade{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.cartao{background:linear-gradient(160deg,rgba(139,92,246,.22),rgba(255,255,255,.04));
border:1px solid rgba(255,255,255,.14);border-radius:22px;padding:20px}
.cartao h3{margin:0 0 4px;font-size:19px}
.meta{color:#b9a8e8;font-size:13px}
.barra{height:12px;background:#2a1a52;border-radius:99px;overflow:hidden;margin:12px 0 6px}
.barra i{display:block;height:100%;background:linear-gradient(90deg,#8b5cf6,#b6f09c);border-radius:99px}
.estado{font-size:12px;font-weight:700;padding:3px 10px;border-radius:99px;background:#365314;color:#d9f99d}
.estado.parado,.estado.esfriando{background:#500f2e;color:#fbcfe8}
.estado.concluído{background:#4c1d95;color:#ddd6fe}
.trilha{display:flex;align-items:center;gap:14px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.1)}
.trilha .barra{flex:1;margin:0}
.alerta{background:rgba(244,114,182,.12);border:1px solid rgba(244,114,182,.4);
border-radius:16px;padding:12px 16px;margin:8px 0}
footer{color:#8f7cc4;font-size:13px;padding:0 32px 28px;max-width:1180px;margin:auto}
</style></head><body>
<header><div class="logo">269</div>
<div><h1>Jovens em <span>Rede</span></h1>
<p class="sub">projetos, estudo e protagonismo juvenil · local e privado</p></div>
<nav class="pills" id="pills"></nav></header>
<main>
<section class="heroi">
<div class="vidro"><div class="rotulo">protagonismo médio</div>
<div class="numero" id="medio">–</div>
<p class="sub">etapas conduzidas, meta, horas de estudo e jovens envolvidos</p></div>
<div class="kpis">
<div class="vidro kpi"><b id="k-projetos">–</b><span class="rotulo">projetos</span></div>
<div class="vidro kpi"><b id="k-jovens">–</b><span class="rotulo">jovens</span></div>
<div class="vidro kpi"><b id="k-horas">–</b><span class="rotulo">horas de estudo</span></div>
<div class="vidro kpi"><b id="k-mov">–</b><span class="rotulo">em movimento</span></div>
</div></section>
<h2>Projetos</h2><section class="grade" id="grade"></section>
<h2>Trilhas</h2><section class="vidro" id="trilhas"></section>
<h2>Alertas</h2><section id="alertas"></section>
</main>
<footer>ARA 269 roda só em 127.0.0.1:2690 — nenhum dado de jovens sai desta máquina.</footer>
<script>
let dados=null, filtro="todas";
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function render(){
  document.getElementById("medio").textContent=dados.protagonismo_medio.toFixed(1);
  document.getElementById("k-projetos").textContent=dados.total_projetos;
  document.getElementById("k-jovens").textContent=dados.total_participantes;
  document.getElementById("k-horas").textContent=Math.round(dados.total_horas_estudo)+"h";
  document.getElementById("k-mov").textContent=dados.em_movimento;
  const trilhas=["todas",...dados.trilhas.map(t=>t.trilha)];
  document.getElementById("pills").innerHTML=trilhas.map(t=>
    `<button class="pill ${t===filtro?"on":""}" onclick="filtro='${esc(t)}';render()">${esc(t)}</button>`).join("");
  document.getElementById("grade").innerHTML=dados.projetos
    .filter(p=>filtro==="todas"||p.trilha===filtro).map(p=>`
    <article class="cartao"><h3>${esc(p.nome)}</h3>
    <div class="meta">${esc(p.area)} · trilha ${esc(p.trilha)} · ${p.participantes} jovens</div>
    <div class="barra"><i style="width:${p.progresso_etapas_pct}%"></i></div>
    <div class="meta">etapas ${esc(p.etapas)} · meta ${p.progresso_meta_pct.toFixed(0)}% ·
    protagonismo <b>${p.protagonismo.toFixed(1)}</b></div>
    <p><span class="estado ${esc(p.estado)}">${esc(p.estado)}</span>
    ${p.proxima_etapa?`<span class="meta"> próxima: ${esc(p.proxima_etapa)}</span>`:""}</p>
    </article>`).join("");
  document.getElementById("trilhas").innerHTML=dados.trilhas.map(t=>`
    <div class="trilha"><b style="min-width:150px">${esc(t.trilha)}</b>
    <div class="barra"><i style="width:${t.protagonismo_medio}%"></i></div>
    <span>${t.protagonismo_medio.toFixed(1)}</span>
    <span class="meta">${t.projetos} projetos · ${t.participantes} jovens · ${Math.round(t.horas_estudo)}h</span></div>`).join("");
  document.getElementById("alertas").innerHTML=dados.alertas.length
    ? dados.alertas.map(a=>`<div class="alerta">! ${esc(a)}</div>`).join("")
    : '<p class="sub">Nenhum projeto esfriando. 🎉</p>';
}
fetch("/api/demo").then(r=>r.json()).then(d=>{dados=d;render();});
</script></body></html>
"""
