(function () {
  'use strict';
  // Hours: [openMinutes, closeMinutes] per JS weekday (0 = Sunday). Monday closed.
  var HOURS = { 0:[480,780], 1:null, 2:[450,960], 3:[450,960], 4:[450,960], 5:[450,960], 6:[480,900] };
  var DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  function fmt(m){ var h=Math.floor(m/60), mm=m%60; return h+':'+(mm<10?'0':'')+mm; }

  /* ---- live open/closed status + today highlight (visitor's local time) ---- */
  function updateStatus(){
    var now=new Date(), d=now.getDay(), mins=now.getHours()*60+now.getMinutes();
    var el=document.getElementById('status'), txt=document.getElementById('status-text');
    var today=HOURS[d], msg, open=false;
    if(today && mins>=today[0] && mins<today[1]){ open=true; msg='Open now until '+fmt(today[1]); }
    else {
      if(today && mins<today[0]){ msg='Closed now. Opens today at '+fmt(today[0]); }
      else {
        for(var i=1;i<=7;i++){
          var n=(d+i)%7;
          if(HOURS[n]){ msg='Closed now. Opens '+(i===1?'tomorrow':DAYS[n])+' at '+fmt(HOURS[n][0]); break; }
        }
      }
    }
    txt.textContent=msg; el.classList.toggle('is-open',open);
    document.querySelectorAll('.hours-table tr').forEach(function(tr){
      var isToday=Number(tr.dataset.day)===d;
      tr.classList.toggle('today',isToday);
      var th=tr.querySelector('th'), tag=th.querySelector('.today-tag');
      if(isToday&&!tag){ tag=document.createElement('span'); tag.className='today-tag'; tag.textContent='Today'; th.appendChild(tag); }
      if(!isToday&&tag){ tag.remove(); }
    });
  }
  updateStatus(); setInterval(updateStatus,60000);

  /* ---- pre-order form ---- */
  var form=document.getElementById('order-form'),
      summary=document.getElementById('error-summary'),
      success=document.getElementById('success'),
      dateInput=document.getElementById('date');
  function pad(n){return n<10?'0'+n:''+n;}
  function iso(d){return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());}
  function parseISO(s){var p=s.split('-');return new Date(+p[0],+p[1]-1,+p[2]);}
  function setMin(){
    var t=new Date(); t.setDate(t.getDate()+1);
    dateInput.min=iso(t);
  }
  setMin();

  var LABELS={name:'Your name',phone:'Phone number',date:'Pick-up date',items:'What would you like'};
  function check(id){
    var v=form.elements[id].value.trim();
    if(id==='name'){ if(!v) return 'Please tell us your name so we can label your order.'; }
    if(id==='phone'){
      if(!v) return 'Please enter a phone number we can reach you on.';
      if(!/^[0-9 +()\-]+$/.test(v)||v.replace(/\D/g,'').length<7) return 'That phone number does not look right. Use at least 7 digits, for example 555 0142.';
    }
    if(id==='date'){
      if(!v) return 'Please choose your pick-up date.';
      var d=parseISO(v);
      if(isNaN(d.getTime())) return 'That date does not look right. Please choose it from the calendar or type it as day, month, year.';
      var now=new Date(), cutoff=new Date(d.getFullYear(),d.getMonth(),d.getDate()-1,18,0);
      if(d.getDay()===1) return 'We are closed on Mondays. Please choose Tuesday to Sunday.';
      if(now>cutoff) return 'Pre-orders close at 18:00 the day before. Please choose a later date.';
    }
    if(id==='items'){ if(!v) return 'Please tell us what you would like, for example 2 sourdough loaves.'; }
    return '';
  }
  function show(id,msg){
    var input=form.elements[id], err=document.getElementById(id+'-err');
    if(msg){ err.textContent=msg; err.hidden=false; input.setAttribute('aria-invalid','true'); }
    else { err.hidden=true; err.textContent=''; input.removeAttribute('aria-invalid'); }
  }
  Object.keys(LABELS).forEach(function(id){
    var inp=form.elements[id];
    inp.addEventListener('blur',function(){ if(inp.value!==''||inp.hasAttribute('aria-invalid')) show(id,check(id)); });
    inp.addEventListener('input',function(){ if(inp.hasAttribute('aria-invalid')) show(id,check(id)); });
  });

  form.addEventListener('submit',function(e){
    e.preventDefault();
    var bad=[];
    Object.keys(LABELS).forEach(function(id){ var m=check(id); show(id,m); if(m) bad.push({id:id,msg:m}); });
    if(bad.length){
      summary.innerHTML='';
      var p=document.createElement('p'); p.textContent=bad.length===1?'There is 1 thing to fix:':'There are '+bad.length+' things to fix:';
      var ul=document.createElement('ul');
      bad.forEach(function(b){
        var li=document.createElement('li'), a=document.createElement('a');
        a.href='#'+b.id; a.textContent=LABELS[b.id]+': '+b.msg;
        a.addEventListener('click',function(ev){ev.preventDefault();form.elements[b.id].focus();});
        li.appendChild(a); ul.appendChild(li);
      });
      summary.appendChild(p); summary.appendChild(ul);
      summary.hidden=false; summary.focus();
      return;
    }
    summary.hidden=true;
    var d=parseISO(form.elements.date.value);
    var nice=DAYS[d.getDay()]+' '+d.getDate()+' '+d.toLocaleString('en-GB',{month:'long'});
    document.getElementById('s-name').textContent=form.elements.name.value.trim();
    document.getElementById('s-msg').textContent='Your pre-order for pick-up on '+nice+' has been received: '+form.elements.items.value.trim();
    form.hidden=true; success.hidden=false; success.focus();
  });
  document.getElementById('again').addEventListener('click',function(){
    form.reset(); Object.keys(LABELS).forEach(function(id){show(id,'');});
    success.hidden=true; form.hidden=false; form.elements.name.focus(); setMin();
  });
})();
