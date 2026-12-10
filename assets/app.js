// Bússola IA — busca/filtro progressivos. A lista já vem no HTML (pré-renderizada);
// sem JavaScript, todas as matérias continuam visíveis e clicáveis.
(function(){
  // Modo claro/escuro: o tema inicial já foi aplicado no <head> (sem flash);
  // aqui só sincronizamos o botão e guardamos a escolha do leitor.
  var themeBtn=document.getElementById('theme-toggle');
  function syncTheme(){
    var dark=document.documentElement.getAttribute('data-theme')==='dark';
    if(!themeBtn)return;
    themeBtn.setAttribute('aria-pressed',dark?'true':'false');
    themeBtn.setAttribute('aria-label',dark?'Ativar modo claro':'Ativar modo escuro');
    var icon=themeBtn.querySelector('.theme-icon');
    var label=themeBtn.querySelector('.theme-label');
    if(icon)icon.textContent=dark?'☀️':'🌙';
    if(label)label.textContent=dark?'Modo claro':'Modo escuro';
  }
  function setTheme(t,save){
    document.documentElement.setAttribute('data-theme',t);
    document.documentElement.style.colorScheme=t;
    if(save){try{localStorage.setItem('bussola-theme',t);}catch(e){}}
    syncTheme();
  }
  if(themeBtn)themeBtn.addEventListener('click',function(){
    setTheme(document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark',true);
  });
  // Sem escolha salva, acompanha a preferência do sistema ao vivo.
  try{
    var mq=window.matchMedia('(prefers-color-scheme: dark)');
    var onSystem=function(e){var saved=null;try{saved=localStorage.getItem('bussola-theme');}catch(err){}
      if(saved!=='dark'&&saved!=='light')setTheme(e.matches?'dark':'light',false);};
    if(mq.addEventListener)mq.addEventListener('change',onSystem);
    else if(mq.addListener)mq.addListener(onSystem);
  }catch(e){}
  syncTheme();
  var input=document.getElementById('busca');
  var cards=[].slice.call(document.querySelectorAll('[data-busca]'));
  var emptySearch=document.getElementById('empty-search');
  var emptyCat=document.getElementById('empty-cat');
  function norm(s){return (s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');}
  function apply(){
    var q=norm(input?input.value.trim():'');
    var visible=0;
    cards.forEach(function(c){
      var ok=!q||norm(c.getAttribute('data-busca')).indexOf(q)>-1;
      c.style.display=ok?'':'none';
      if(ok)visible++;
    });
    // Mensagens separadas: busca sem resultado x editoria vazia.
    // Nunca exibidas antes da interação (estado inicial vem do HTML).
    if(emptySearch)emptySearch.style.display=(q&&visible===0)?'block':'none';
    if(emptyCat)emptyCat.style.display=(!q&&visible===0&&cards.length===0)?'block':'none';
    return visible;
  }
  if(input){
    input.addEventListener('input',apply);
    input.addEventListener('keydown',function(e){
      if(e.key==='Enter'){e.preventDefault();apply();
        var t=document.getElementById('ultimas');if(t)t.scrollIntoView({behavior:'smooth'});}
    });
    var btn=document.getElementById('busca-btn');
    if(btn)btn.addEventListener('click',function(){apply();
      var t=document.getElementById('ultimas');if(t)t.scrollIntoView({behavior:'smooth'});});
  }
  // Newsletter: abre o e-mail do leitor com o pedido pronto (sem coleta no site).
  var form=document.getElementById('nl-form');
  if(form)form.addEventListener('submit',function(e){
    e.preventDefault();
    var mail=document.getElementById('nl-email').value.trim();
    if(!mail)return;
    var a=document.createElement('a');
    a.href='mailto:ney-2019@hotmail.com?subject='+encodeURIComponent('Inscrição na newsletter da Bússola IA')+'&body='+encodeURIComponent('Olá! Quero receber a newsletter gratuita da Bússola IA neste e-mail: '+mail);
    document.body.appendChild(a);a.click();a.remove();
  });
  function copyText(id,btn,label){
    var el=document.getElementById(id);if(!el)return;
    function done(){var old=btn.textContent;btn.textContent='✓ '+label;setTimeout(function(){btn.textContent=old;},2500);}
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(el.textContent.trim()).then(done).catch(done);}else{done();}
  }
  var pix=document.getElementById('copy-pix');
  if(pix)pix.addEventListener('click',function(){copyText('pix-key',pix,'Chave Pix copiada');});
  var pp=document.getElementById('copy-paypal');
  if(pp)pp.addEventListener('click',function(){copyText('paypal-mail',pp,'E-mail copiado');});
  // Data/hora de Brasília no topo (progressivo; o HTML já traz uma data).
  function tick(){
    try{
      var now=new Date();
      var longo=new Intl.DateTimeFormat('pt-BR',{timeZone:'America/Sao_Paulo',weekday:'long',day:'numeric',month:'long',year:'numeric'}).format(now);
      var hora=new Intl.DateTimeFormat('pt-BR',{timeZone:'America/Sao_Paulo',hour:'2-digit',minute:'2-digit',hour12:false}).format(now);
      var ano=new Intl.DateTimeFormat('pt-BR',{timeZone:'America/Sao_Paulo',year:'numeric'}).format(now);
      var e1=document.getElementById('bussola-hoje');if(e1)e1.textContent=longo.charAt(0).toUpperCase()+longo.slice(1);
      var e2=document.getElementById('bussola-hora');if(e2)e2.textContent=hora;
      var e3=document.getElementById('bussola-ano');if(e3)e3.textContent=ano;
    }catch(e){}
  }
  tick();setInterval(tick,30000);
})();
