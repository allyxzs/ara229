"""Página web: grafite azul, mesa redonda de partes, acordo em cláusulas."""

PAGINA = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 229 · Mediação de Conflitos</title>
<style>
:root{--bg:#0b1220;--vidro:rgba(148,184,255,.08);--borda:rgba(148,184,255,.22);
--texto:#e8eefc;--mut:#93a7cf;--azul:#4da3ff;--verde:#37d99a;--rosa:#ff5d73}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:var(--texto);
background:radial-gradient(900px 500px at 85% -10%,#173a75 0,transparent 60%),
radial-gradient(700px 500px at -10% 110%,#0e2c52 0,transparent 55%),var(--bg);min-height:100vh}
header{display:flex;gap:14px;align-items:center;padding:22px 30px;flex-wrap:wrap}
.logo{width:52px;height:52px;border-radius:16px;background:linear-gradient(135deg,#4da3ff,#37d99a);
display:grid;place-items:center;font-weight:900;color:#06121f;font-size:20px}
h1{margin:0;font-size:26px}header p{margin:2px 0 0;color:var(--mut)}
nav{margin-left:auto;display:flex;gap:8px;flex-wrap:wrap}
nav span{padding:8px 14px;border:1px solid var(--borda);border-radius:999px;background:var(--vidro);font-size:14px}
nav span.ativo{background:var(--azul);color:#06121f;font-weight:700;border-color:transparent}
main{display:grid;grid-template-columns:400px 1fr;gap:20px;padding:6px 30px 34px;max-width:1380px;margin:auto}
@media(max-width:900px){main{grid-template-columns:1fr}}
.cartao{background:var(--vidro);border:1px solid var(--borda);border-radius:24px;padding:22px;backdrop-filter:blur(10px)}
.mesa{position:relative;width:300px;height:300px;margin:8px auto}
.tampo{position:absolute;inset:52px;border-radius:50%;border:2px solid var(--azul);
background:radial-gradient(circle at 50% 40%,rgba(77,163,255,.35),rgba(11,18,32,.2) 70%);
display:grid;place-items:center;text-align:center;padding:20px}
.tampo b{font-size:44px;line-height:1}.tampo small{color:var(--mut)}
.cadeira{position:absolute;transform:translate(-50%,-50%);background:#12244a;border:1px solid var(--borda);
padding:8px 12px;border-radius:999px;font-size:13px;white-space:nowrap}
.tema{display:grid;grid-template-columns:1fr auto;gap:6px;padding:12px 0;border-bottom:1px dashed var(--borda)}
.barra{grid-column:1/-1;height:10px;border-radius:99px;background:#1b2947;overflow:hidden}
.barra i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--azul),var(--verde))}
.tema small{color:var(--mut)}
ol.clausulas{margin:0;padding-left:22px;display:grid;gap:12px;line-height:1.55}
ol.clausulas li::marker{color:var(--azul);font-weight:800}
textarea{width:100%;min-height:170px;background:#0a1526;color:var(--texto);border:1px solid var(--borda);
border-radius:16px;padding:12px;font-family:ui-monospace,monospace;font-size:13px}
button{margin-top:12px;background:linear-gradient(90deg,var(--azul),var(--verde));border:0;color:#06121f;
font-weight:800;padding:12px 20px;border-radius:999px;cursor:pointer}
.risco{color:#ffb3bc}.mut{color:var(--mut)}h2{margin:0 0 14px;font-size:19px}
</style></head><body>
<header><div class="logo">229</div>
<div><h1>Mediação de Conflitos</h1><p>Acordos e reparação em disputas cotidianas — mesa local, nada sai da máquina.</p></div>
<nav><span class="ativo">Mesa</span><span>Temas</span><span>Cláusulas</span><span>Riscos</span></nav></header>
<main>
<section class="cartao"><h2>A mesa redonda</h2><div class="mesa" id="mesa"></div>
<p class="mut" id="veredito"></p>
<h2 style="margin-top:22px">Seu caso (JSON)</h2>
<textarea id="entrada" aria-label="Caso em JSON"></textarea>
<button id="mediar">Sentar à mesa</button>
<p class="mut">Segredos no texto são mascarados na saída. Isto organiza a conversa — não é aconselhamento jurídico.</p></section>
<section style="display:grid;gap:20px;align-content:start">
<div class="cartao"><h2>Temas e tensão</h2><div id="temas"></div></div>
<div class="cartao"><h2>Acordo em cláusulas</h2><ol class="clausulas" id="clausulas"></ol></div>
<div class="cartao"><h2>Riscos da conversa</h2><div id="riscos"></div></div>
</section></main>
<script>
const $=id=>document.getElementById(id);
function mostrar(r){
 const mesa=$('mesa');mesa.innerHTML='';
 const tampo=document.createElement('div');tampo.className='tampo';
 tampo.innerHTML='<div><b>'+r.viabilidade+'</b><br><small>viabilidade / 100</small></div>';mesa.appendChild(tampo);
 r.partes.forEach((nome,i)=>{const a=(i/r.partes.length)*Math.PI*2-Math.PI/2;
  const c=document.createElement('div');c.className='cadeira';c.textContent=nome;
  c.style.left=(150+Math.cos(a)*132)+'px';c.style.top=(150+Math.sin(a)*132)+'px';mesa.appendChild(c);});
 $('veredito').textContent=r.disputa+' — '+r.veredito+'.';
 $('temas').innerHTML=r.temas.map(t=>'<div class="tema"><b>'+t.tema+'</b><span>'+t.tensao+'</span>'+
  '<small>'+t.leitura+'</small><small>flex. '+t.flexibilidade_media+'</small>'+
  '<div class="barra"><i style="width:'+(t.tensao/25*100)+'%"></i></div></div>').join('');
 $('clausulas').innerHTML=r.clausulas.map(c=>'<li>'+c+'</li>').join('');
 $('riscos').innerHTML=r.riscos.map(x=>'<p class="risco">• '+x+'</p>').join('');
}
async function demo(){const r=await (await fetch('/api/demo')).json();mostrar(r.resultado);
 $('entrada').value=JSON.stringify(r.caso,null,2);}
$('mediar').onclick=async()=>{try{const caso=JSON.parse($('entrada').value);
 const resp=await fetch('/api/mediar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(caso)});
 const r=await resp.json();if(!resp.ok)throw new Error(r.erro||'erro');mostrar(r);}
 catch(e){$('veredito').textContent='Não deu: '+e.message;}};
demo();
</script></body></html>
"""
