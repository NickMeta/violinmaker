// Reveal on scroll
(function(){
  var els=document.querySelectorAll('.reveal');
  if(!('IntersectionObserver' in window)){els.forEach(function(e){e.classList.add('in')});return;}
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}})},{rootMargin:'0px 0px -10% 0px'});
  els.forEach(function(e){io.observe(e)});
})();
// Preview: display-font switcher (remove before launch)
(function(){
  var root=document.documentElement,box=document.getElementById('fonts');if(!box)return;
  var saved=null;try{saved=localStorage.getItem('kv-font')}catch(e){}
  if(saved)root.setAttribute('data-font',saved);
  function sync(){box.querySelectorAll('button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.f===root.getAttribute('data-font'))})}
  box.addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;root.setAttribute('data-font',b.dataset.f);try{localStorage.setItem('kv-font',b.dataset.f)}catch(e){}sync()});
  sync();
})();

// Background film: pause button and reduced-motion
(function(){
  var v=document.querySelector('.vhero-film'),b=document.getElementById('film-toggle');if(!v)return;
  if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){v.pause();v.removeAttribute('autoplay');}
  if(!b)return;
  b.addEventListener('click',function(){if(v.paused){v.play();b.textContent='Pause film';b.setAttribute('aria-pressed','false');}else{v.pause();b.textContent='Play film';b.setAttribute('aria-pressed','true');}});
})();
