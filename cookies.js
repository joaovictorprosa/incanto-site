/* Aviso de cookies da Incanto: guarda a escolha e libera Google e Meta só com consentimento */
(function(){
'use strict';
var KEY='incanto_consent';
function get(){try{return localStorage.getItem(KEY);}catch(e){return null;}}
function set(v){try{localStorage.setItem(KEY,v);localStorage.setItem(KEY+'_data',new Date().toISOString());}catch(e){}}
function apply(v){
  var g=v==='all'?'granted':'denied';
  if(window.gtag)gtag('consent','update',{ad_storage:g,ad_user_data:g,ad_personalization:g,analytics_storage:g});
  if(window.fbq)fbq('consent',v==='all'?'grant':'revoke');
  window.dataLayer&&dataLayer.push({event:'consentimento',consentimento:v});
}
var css='.ck{position:fixed;left:16px;bottom:16px;z-index:90;max-width:420px;background:#0A0A0A;color:#FAF8F4;border:1px solid rgba(201,162,75,.5);box-shadow:0 20px 60px rgba(0,0,0,.55);padding:22px;display:flex;flex-direction:column;gap:14px;font:300 14px/1.6 Poppins,Arial,sans-serif}'+
'.ck p{margin:0}.ck b{font:400 22px/1.2 "Cormorant Garamond",Georgia,serif;font-weight:400}.ck a{color:#E2C47A;text-decoration:underline}'+
'.ck .bt{display:flex;gap:8px;flex-wrap:wrap}.ck button{min-height:44px;padding:0 18px;font:500 10px/1 Poppins,Arial,sans-serif;letter-spacing:.22em;text-transform:uppercase;cursor:pointer;border:1px solid #C9A24B;background:transparent;color:#FAF8F4}.ck button.f{background:#C9A24B;color:#0A0A0A}.ck button:hover{background:#E2C47A;color:#0A0A0A;border-color:#E2C47A}'+
'body.ck-on .fbar{display:none!important}@media(max-width:560px){.ck{left:10px;right:10px;bottom:10px;max-width:none}.ck .bt button{flex:1}}';
function show(){
  if(document.getElementById('ck'))return;
  var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
  var d=document.createElement('div');d.className='ck';d.id='ck';d.setAttribute('role','dialog');d.setAttribute('aria-label','Aviso de cookies');
  d.innerHTML='<b>Um docinho de cookie?</b><p>Usamos cookies para entender como você navega e para mostrar nossos doces a quem gosta deles. Os essenciais fazem o site funcionar; os de análise e marketing só com a sua permissão. <a href="/privacidade/">Saiba mais</a></p><div class="bt"><button type="button" class="f" data-v="all">Aceitar todos</button><button type="button" data-v="necessary">Só os essenciais</button></div>';
  document.body.appendChild(d);document.body.classList.add('ck-on');
  d.addEventListener('click',function(e){var b=e.target.closest('button[data-v]');if(!b)return;var v=b.getAttribute('data-v');set(v);apply(v);d.remove();document.body.classList.remove('ck-on');});
}
window.incantoCookies=function(){var d=document.getElementById('ck');if(d)d.remove();show();};
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('[data-cookies]');if(a){e.preventDefault();window.incantoCookies();}});
function start(){var c=get();if(c==='all'||c==='necessary'){return;}setTimeout(show,1200);}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
