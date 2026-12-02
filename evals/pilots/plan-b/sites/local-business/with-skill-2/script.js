(function(){
  var DAYS=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  var HOURS={0:'8:00 to 13:00',1:null,2:'7:30 to 16:00',3:'7:30 to 16:00',4:'7:30 to 16:00',5:'7:30 to 16:00',6:'8:00 to 15:00'};
  var now=new Date(), d=now.getDay();

  // Highlight today's row, based on the visitor's device clock.
  var row=document.querySelector('.hours tr[data-day="'+d+'"]');
  if(row)row.classList.add('is-today');
  var line=document.getElementById('today-line');
  if(line){line.textContent='Today, '+DAYS[d]+': '+(HOURS[d]?HOURS[d].replace(' to ','–'):'closed');line.hidden=false;}

  var form=document.getElementById('preorder-form');
  var summary=document.getElementById('error-summary');
  var success=document.getElementById('form-success');
  var dateInput=document.getElementById('date');

  function pad(n){return String(n).padStart(2,'0');}
  function iso(dt){return dt.getFullYear()+'-'+pad(dt.getMonth()+1)+'-'+pad(dt.getDate());}
  function earliest(){ // pre-orders close 18:00 the day before
    var e=new Date(); e.setHours(0,0,0,0); e.setDate(e.getDate()+(new Date().getHours()>=18?2:1)); return e;
  }
  dateInput.min=iso(earliest());

  var rules={
    name:function(v){return v.trim()?'':'Enter your name.';},
    phone:function(v){
      if(!v.trim())return 'Enter a phone number so we can reach you.';
      var digits=v.replace(/\D/g,'');
      return (/^[\d\s()+\-.]+$/.test(v)&&digits.length>=7&&digits.length<=15)?'':'Enter a phone number using digits only, for example 555 0142.';
    },
    date:function(v){
      if(!v)return 'Choose a pick-up date.';
      var p=v.split('-').map(Number); var dt=new Date(p[0],p[1]-1,p[2]);
      if(isNaN(dt)||p.length!==3)return 'Enter the date as day, month and year.';
      if(dt<earliest())return 'Pre-orders close at 18:00 the day before. Choose '+(new Date().getHours()>=18?'a date from the day after tomorrow.':'tomorrow or a later date.');
      if(dt.getDay()===1)return 'We’re closed on Mondays. Choose another day.';
      return '';
    },
    items:function(v){return v.trim()?'':'Tell us what you’d like, for example 2 sourdough loaves.';}
  };
  var labels={name:'Your name',phone:'Phone number',date:'Pick-up date',items:'What would you like?'};

  function setError(id,msg){
    var input=document.getElementById(id), err=document.getElementById(id+'-err'), field=input.closest('.field');
    err.textContent=msg?'Error: '+msg:''; err.hidden=!msg;
    field.classList.toggle('invalid',!!msg);
    if(msg)input.setAttribute('aria-invalid','true');else input.removeAttribute('aria-invalid');
  }
  Object.keys(rules).forEach(function(id){
    var el=document.getElementById(id);
    el.addEventListener('blur',function(){if(el.value||el.getAttribute('aria-invalid'))setError(id,rules[id](el.value));});
    el.addEventListener('input',function(){if(el.getAttribute('aria-invalid'))setError(id,rules[id](el.value));});
  });

  form.addEventListener('submit',function(e){
    e.preventDefault(); success.hidden=true;
    var errors=[];
    Object.keys(rules).forEach(function(id){
      var msg=rules[id](document.getElementById(id).value); setError(id,msg);
      if(msg)errors.push({id:id,msg:msg});
    });
    var ul=summary.querySelector('ul'); ul.textContent='';
    if(errors.length){
      errors.forEach(function(x){
        var li=document.createElement('li'),a=document.createElement('a');
        a.href='#'+x.id; a.textContent=labels[x.id]+': '+x.msg;
        a.addEventListener('click',function(ev){ev.preventDefault();document.getElementById(x.id).focus();});
        li.appendChild(a); ul.appendChild(li);
      });
      summary.hidden=false; summary.focus(); return;
    }
    summary.hidden=true;
    var name=document.getElementById('name').value.trim();
    var p=dateInput.value.split('-').map(Number);
    var pretty=new Date(p[0],p[1]-1,p[2]).toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long'});
    success.textContent='';
    var s=document.createElement('strong'); s.textContent='Thank you, '+name+'. Your pre-order is in.';
    var m=document.createElement('p'); m.textContent='Pick-up: '+pretty+'.';
    var n=document.createElement('p'); n.textContent='This is a demonstration form and nothing has been sent. To place a real order, call 555 0142 or email hello@saltandember.example.';
    success.append(s,m,n); success.hidden=false; success.focus();
    form.reset(); success.scrollIntoView({block:'center'});
  });
})();
