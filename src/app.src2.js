(function(){
var d=document,w=window;
var b=d.querySelector('.burger'),n=d.querySelector('.nav');
if(b){b.addEventListener('click',function(){n.classList.toggle('open');b.classList.toggle('on')});
n.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){n.classList.remove('open');b.classList.remove('on')})})}
var hd=d.querySelector('.hd');if(hd)
w.addEventListener('scroll',function(){hd.classList.toggle('scrolled',w.scrollY>30)},{passive:true});
var els=d.querySelectorAll('.rv');
if('IntersectionObserver' in w){var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})},{threshold:.14});els.forEach(function(e){io.observe(e)})}
else{els.forEach(function(e){e.classList.add('in')})}
var f=d.querySelector('#cform');
if(f){f.addEventListener('submit',function(e){e.preventDefault();var o=f.querySelector('.ok'),bt=f.querySelector('button[type=submit]');
if(!f.checkValidity()){f.reportValidity();return}
bt.disabled=true;o.className='ok';
fetch('/send.php',{method:'POST',body:new FormData(f)}).then(function(r){return r.json().catch(function(){return{ok:false}})}).then(function(r){
if(r&&r.ok){o.textContent=f.getAttribute('data-ok');o.className='ok show';f.reset()}else{o.textContent=f.getAttribute('data-ko');o.className='ok show err'}
}).catch(function(){o.textContent=f.getAttribute('data-ko');o.className='ok show err'}).then(function(){bt.disabled=false})})}
})();
(function(){
var d=document;
d.querySelectorAll('.hero').forEach(function(hr){
var sl=hr.querySelectorAll('.sld');if(!sl.length)return;
var tx=hr.querySelectorAll('.stx'),dt=hr.querySelectorAll('.dots button'),i=0,t;
function go(n){sl[i].classList.remove('on');tx[i].classList.remove('on');dt[i].classList.remove('on');
i=(n+sl.length)%sl.length;sl[i].classList.add('on');tx[i].classList.add('on');dt[i].classList.add('on')}
function run(){clearInterval(t);t=setInterval(function(){go(i+1)},5000)}
dt.forEach(function(b,k){b.addEventListener('click',function(){go(k);run()})});
var p=hr.querySelector('.arw.pv'),n=hr.querySelector('.arw.nx');
if(p)p.addEventListener('click',function(){go(i-1);run()});
if(n)n.addEventListener('click',function(){go(i+1);run()});
var sx=null,sy=null;
hr.addEventListener('touchstart',function(e){sx=e.touches[0].clientX;sy=e.touches[0].clientY},{passive:true});
hr.addEventListener('touchend',function(e){if(sx===null)return;var dx=e.changedTouches[0].clientX-sx,dy=e.changedTouches[0].clientY-sy;sx=null;
if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.3){go(dx<0?i+1:i-1);run()}},{passive:true});
d.addEventListener('visibilitychange',function(){if(!d.hidden)run()});
run();
});
})();
