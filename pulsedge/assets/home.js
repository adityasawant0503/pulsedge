// Homepage: the day's news drawn as a pulse, real examples for each verdict, the "your stocks" demo, the day by the clock,
// the track record table, reviews and the email form. Everything shown comes from data/*.json (formats in data/README.md).
(function(){
  "use strict";
  var FORM="https://formspree.io/f/mkjoaaga";
  function $(id){return document.getElementById(id)}
  function el(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e}
  function svg(tag,at){var e=document.createElementNS("http://www.w3.org/2000/svg",tag);for(var k in at)e.setAttribute(k,at[k]);return e}
  function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
  function getJson(u){return fetch(u,{cache:"no-store"}).then(function(r){if(!r.ok)throw new Error(u);return r.json()})}
  function num(n){return Number(n).toLocaleString("en-IN")}
  function istDay(iso){return new Date(iso).toLocaleDateString("en-CA",{timeZone:"Asia/Kolkata"})}
  function hhmm(iso){var t=new Date(iso);return isNaN(t)?"":t.toLocaleTimeString("en-IN",{timeZone:"Asia/Kolkata",hour:"2-digit",minute:"2-digit",hour12:false})}
  function mins(iso){var p=hhmm(iso).split(":");return +p[0]*60+ +p[1]}
  function nice(d,o){return new Date(d+"T12:00:00+05:30").toLocaleDateString("en-IN",Object.assign({timeZone:"Asia/Kolkata"},o))}

  // ---------- header menu ----------
  var menu=$("menu"),nav=$("nav");
  function openMenu(o){menu.setAttribute("aria-expanded",String(o));menu.setAttribute("aria-label",o?"Close menu":"Open menu");nav.classList.toggle("open",o)}
  menu.addEventListener("click",function(){openMenu(menu.getAttribute("aria-expanded")!=="true")});
  nav.addEventListener("click",function(e){if(e.target.closest("a"))openMenu(false)});
  document.addEventListener("keydown",function(e){if(e.key==="Escape"&&nav.classList.contains("open")){openMenu(false);menu.focus()}});

  // ---------- one headline ----------
  var NAMES={};
  function short(n){
    n=String(n||"").trim().replace(/\s+(Limited|Ltd\.?)$/i,"").replace(/\s+\((?:India|I)\)$/i,"");
    return n.length>5&&n===n.toUpperCase()?n.toLowerCase().replace(/\b[a-z]/g,function(c){return c.toUpperCase()}):n;
  }
  // a name for tight places: the first words that fit
  function tight(n,max){var o="";n.split(" ").forEach(function(w,i){if(!i||(o&&(o+" "+w).length<=max&&o.slice(-1)!==" "))o=(o+" "+w).trim();else o+=" "});return o.trim().replace(/\s+(&|and|of|the)$/i,"")}
  function name(sym){return NAMES[sym]||sym}
  function verdict(x){var c=String(x.call||"").toLowerCase();return c==="buy"||c==="sell"||c==="act"?"act":c==="watch"?"watch":"ignore"}
  var WORD={act:"Act",watch:"Watch",ignore:"Ignore"};
  function clean(h){
    h=String(h||"").split("|SUBJECT")[0].trim();
    var m=h.match(/^(.+?)\s*:\s+(.+)$/);
    if(m){
      var rest=m[2].replace(/^.{3,90}?\s+has\s+(?:informed|submitted to|intimated)\s*(?:the|to the)?\s*Exchange\s*(?:about|regarding|that|the|,)?\s*/i,"").replace(/^['"\u2018\u201c]+|['"\u2019\u201d.]+$/g,"").trim();
      if(rest)h=short(m[1])+": "+rest.charAt(0).toUpperCase()+rest.slice(1);
    }
    return h;
  }
  function line(x){return x.plain||clean(x.headline)}
  // who a headline is about: the matched companies, or the name an exchange filing starts with
  function who(x){
    if(x.co.length)return x.co.slice(0,2).map(name).join(", ")+(x.co.length>2?" and "+(x.co.length-2)+" more":"");
    var m=/announcement/i.test(x.source||"")&&String(x.headline).match(/^(.{3,60}?)\s*:/);
    return m?short(m[1]):"";
  }
  function why(x){
    var r=Array.isArray(x.reason)?x.reason.join(". "):String(x.reason||"");
    if(x.why)return x.why;
    if(r&&!/keyword rules/i.test(r))return r;
    return "Sorted by keyword rules"+(x.category?" as "+String(x.category).toLowerCase():"")+".";
  }
  function srcName(x){return String(x.source||"").replace("Announcements","filing")}
  function link(x,text){var a=el("a",null,text);a.href=x.url;a.target="_blank";a.rel="noopener";return a}

  // ---------- the pulse ----------
  var ITEMS=[],DAY=[],dayDate="",sel=null,focus="",plot=$("pl"),S=$("pl-svg"),xs=[];
  function chooseDay(){
    var by={};ITEMS.forEach(function(x){(by[x.day]=by[x.day]||[]).push(x)});
    var days=Object.keys(by).sort().reverse();
    dayDate=days.filter(function(d){return by[d].length>=80})[0]||days.sort(function(a,b){return by[b].length-by[a].length})[0]||"";
    DAY=(by[dayDate]||[]).slice().sort(function(a,b){return a.ts-b.ts});
  }
  function inFocus(x){return !focus||x.co.indexOf(focus)>=0}
  function top(list,n){return list.slice().sort(function(a,b){return (verdict(b)==="act")-(verdict(a)==="act")||b.imp-a.imp||b.ts-a.ts}).slice(0,n)}
  function tallest(list,n){return list.slice().sort(function(a,b){return b.imp-a.imp||(b.co.length>0)-(a.co.length>0)||a.ts-b.ts}).slice(0,n)}
  function drawPulse(animate){
    var W=plot.clientWidth,H=plot.clientHeight;if(!W||!DAY.length)return;
    var phone=W<620,base=H-46,peak=base-34,step=phone?3.4:4.2;
    var lo=Math.max(300,Math.min(480,Math.floor(DAY[0].m/60)*60)),hi=Math.max(1080,Math.ceil((DAY[DAY.length-1].m+1)/60)*60);
    function X(m){return Math.max(0,m-lo)/(hi-lo)*W}
    function Y(x){return 3+Math.pow(Math.min(100,x.imp)/88,1.7)*peak}
    S.textContent="";S.setAttribute("viewBox","0 0 "+W+" "+H);
    // time axis: hours, with the market's open and close named
    var marks=[[555,phone?"9:15":"9:15 market opens"],[930,phone?"15:30":"15:30 market closes"]],used=[];
    marks.forEach(function(k){used.push(X(k[0]))});
    for(var h=Math.ceil(lo/180)*180;h<=hi;h+=180)if(used.every(function(u){return Math.abs(u-X(h))>(phone?52:150)}))marks.push([h,h/60+":00"]);
    marks.forEach(function(k){
      var x=X(k[0]),anc=x<30?"start":x>W-30?"end":"middle",main=k[0]===555||k[0]===930;
      S.appendChild(svg("line",{x1:x,x2:x,y1:main?0:base+10,y2:base+20,"class":"tk"}));
      var t=svg("text",{x:x,y:H-4,"text-anchor":anc});t.textContent=k[1];S.appendChild(t);
    });
    // one spike per slot of a few pixels: the most important headline in that slot
    var slots={};DAY.forEach(function(x){var s=Math.round(X(x.m)/step),o=slots[s];x.px=Math.min(W-2,Math.max(2,s*step));if(inFocus(x)&&(!o||!inFocus(o)||x.imp>o.imp)||!o)slots[s]=x});
    function beat(x,k){var y=Y(x)*(k||1),p=x.px;return "L"+(p-step*.42).toFixed(1)+" "+base+"L"+p.toFixed(1)+" "+(base-y).toFixed(1)+"L"+(p+step*.3).toFixed(1)+" "+(base+Math.min(9,y*.12)).toFixed(1)+"L"+(p+step*.5).toFixed(1)+" "+base}
    var keys=Object.keys(slots).map(Number).sort(function(a,b){return a-b}),best=tallest(DAY.filter(inFocus),focus?40:phone?4:7);
    var g=svg("g",{"class":animate?"draw":""}),d="M0 "+base,hiD="";
    keys.forEach(function(k){var x=slots[k];d+=beat(x);if(best.indexOf(x)>=0||(focus&&inFocus(x)))hiD+="M"+(x.px-step*.42).toFixed(1)+" "+base+beat(x).slice(beat(x).indexOf("L",1))});
    d+="L"+W+" "+base;
    g.append(svg("path",{d:d,"class":"ln lo"}),svg("path",{d:hiD,"class":"ln hi"}));
    // name the tallest ones, where there is room
    var taken=[],n=0,room=phone?88:130;
    best.forEach(function(x){
      var w=focus?hhmm(x.time):who(x);if(!w||n>=(phone?2:4))return;
      if(!focus)w=tight(w,20);
      if(taken.some(function(t){return Math.abs(t-x.px)<room}))return;
      taken.push(x.px);n++;
      var end=x.px>W-room,t=svg("text",{x:x.px+(end?-7:7),y:Math.max(14,base-Y(x)+4),"class":"lb","text-anchor":end?"end":"start"});t.textContent=w;g.appendChild(t);
    });
    S.appendChild(g);
    var c=svg("g",{id:"pl-cur"});S.appendChild(c);
    xs={base:base,Y:Y};plot.classList.toggle("few",!!focus);
    if(sel)mark();
  }
  function mark(){
    var c=$("pl-cur");if(!c||!sel)return;c.textContent="";
    c.append(svg("line",{x1:sel.px,x2:sel.px,y1:xs.base-xs.Y(sel),y2:plot.clientHeight+24,"class":"cur"}),svg("circle",{cx:sel.px,cy:xs.base-xs.Y(sel),r:5,"class":"dot"}));
  }
  function read(x){
    sel=x;$("pl-at").textContent=hhmm(x.time);
    var t=$("pl-tx"),by=el("span","by");t.textContent="";
    t.appendChild(el("b",null,line(x)));
    by.append(el("span","vd "+verdict(x),WORD[verdict(x)]),document.createTextNode("\u2002"+[who(x),"from "+srcName(x)].filter(Boolean).join(", ")));
    if(x.why)by.appendChild(document.createTextNode(". "+x.why));
    t.appendChild(by);
    var l=DAY.filter(inFocus),i=l.indexOf(x);$("pl-prev").disabled=i<=0;$("pl-next").disabled=i>=l.length-1;
    mark();
  }
  function stepBy(k){var l=DAY.filter(inFocus),i=l.indexOf(sel);if(l[i+k])read(l[i+k])}
  $("pl-prev").onclick=function(){stepBy(-1)};$("pl-next").onclick=function(){stepBy(1)};
  function near(e){
    var p=e.clientX-plot.getBoundingClientRect().left,b=null,bd=1e9;
    DAY.forEach(function(x){if(!inFocus(x))return;var d=Math.abs(x.px-p)-Math.min(6,x.imp/12);if(d<bd){bd=d;b=x}});
    if(b&&b!==sel)read(b);
  }
  plot.addEventListener("pointermove",near);plot.addEventListener("pointerdown",near);
  function caption(){
    var c=$("pl-cap"),n=DAY.filter(inFocus).length;c.textContent="";
if(focus)c.append(el("b",null,"If you own "+name(focus)+", "+n+" of "+num(DAY.length)+" headlines "+(n===1?"was":"were")+" for you"),document.createTextNode(" on "+nice(dayDate,{weekday:"long",day:"numeric",month:"long"})+"."));
    else c.append(el("b",null,nice(dayDate,{weekday:"long",day:"numeric",month:"long"})+", "+num(DAY.length)+" headlines."),document.createTextNode(" The taller the spike, the more the headline matters."));
  }
  function picks(){
    var n={},box=$("pl-pick");DAY.forEach(function(x){x.co.forEach(function(s){n[s]=(n[s]||0)+(verdict(x)==="ignore"?.2:1)+x.imp/200})});
    // companies that filter to a handful of headlines show the point best; the busiest of those is chosen to start
    var cnt=function(s){return DAY.filter(function(x){return x.co.indexOf(s)>=0}).length};
    var list=Object.keys(n).filter(function(s){return cnt(s)>=2&&DAY.some(function(x){return x.co.indexOf(s)>=0&&x.imp>=50})}).sort(function(a,b){var t=function(s){return Math.max.apply(0,DAY.filter(function(x){return x.co.indexOf(s)>=0}).map(function(x){return x.imp}))};return t(b)-t(a)||n[b]-n[a]}).slice(0,3);
    focus=list[0]||"";
    box.textContent="";
    list.concat([""]).forEach(function(s){
      var b=el("button",null,s?tight(name(s),18):"All headlines");b.type="button";b.setAttribute("aria-pressed",String(s===focus));
      b.onclick=function(){focus=s;Array.prototype.forEach.call(box.children,function(c){c.setAttribute("aria-pressed",String(c===b))});drawPulse();caption();read(tallest(DAY.filter(inFocus),1)[0])};
      box.appendChild(b);
    });
  }
  var rz;addEventListener("resize",function(){clearTimeout(rz);rz=setTimeout(function(){drawPulse()},120)});

  // ---------- a real example for each verdict ----------
  function examples(){
    ["act","watch","ignore"].forEach(function(v){
      var box=$("ex-"+v),l=ITEMS.filter(function(x){return verdict(x)===v&&x.plain&&x.url});
      if(v!=="act")l=l.filter(function(x){return x.day===dayDate});
      if(v==="ignore")l=l.filter(function(x){return who(x)&&!/^the company/i.test(x.plain)}).concat(l);
      else l=top(l,20).filter(function(x){return x.co.length}).concat(top(l,1));
      var x=l[0];if(!x)return;
      var w=who(x),t=line(x);
      box.textContent="";box.append(el("b",null,"From "+nice(x.day,{day:"numeric",month:"long"})),document.createTextNode((w&&!t.toLowerCase().includes(w.split(" ")[0].toLowerCase())?w+": ":"")+t+" "),link(x,"Read the source"));
    });
  }

  // ---------- the day by the clock ----------
  function theDay(pm,dg){
    var a=$("d-am"),d=$("d-day"),p=$("d-pm");
    if(pm&&Array.isArray(pm.checklist)&&pm.checklist.length){
      var t=el("table"),b=el("tbody");
      var label={"GIFT Nifty":"GIFT Nifty","US close":"US markets","Asian markets":"Asia","DXY":"Rupee and dollar","Brent":"Brent crude","India VIX":"India VIX"};
      pm.checklist.slice(0,6).forEach(function(c){
        var k=Object.keys(label).filter(function(k){return c.title.indexOf(k)===0})[0],r=el("tr"),v=String(c.value||"").split(" \u00b7 ");
        r.append(el("th",null,k?label[k]:c.title),el("td","n",(v.length>1&&/pts/.test(v[1])?v[0]+", "+v[1]:v[0]).replace(/\s+\u2014\s+/g,", ").replace(/^Asia (\w)/,function(_,c){return c.toUpperCase()})));r.firstChild.scope="row";b.appendChild(r);
      });
      t.append(el("caption","sr","From the latest brief"),b);a.textContent="";a.appendChild(t);
    }
    var x=top(ITEMS.filter(function(x){return x.plain&&x.co.length}),1)[0];
    if(x){
      var m=el("div","msg"),h=el("div"),f=el("p","small");
      h.append(el("span","vd "+verdict(x),WORD[verdict(x)]),document.createTextNode("\u2002"),el("b",null,who(x)));
      f.append(document.createTextNode("Published "+hhmm(x.time)+", "+nice(x.day,{day:"numeric",month:"long"})+". "),x.url?link(x,"Source"):"");
      m.append(h,el("p",null,x.plain+(x.why?" "+x.why:"")),f);d.textContent="";d.appendChild(m);
    }
    if(dg){
      var n=(dg.act||0)+(dg.watch||0)+(dg.ignored||0),t2=el("table"),b2=el("tbody");
      [["Headlines read",n],["Act",dg.act],["Watch",dg.watch],["Ignored, with the reason kept",dg.ignored]].forEach(function(r){var tr=el("tr");tr.append(el("th",null,r[0]),el("td","n",num(r[1]||0)));tr.firstChild.scope="row";b2.appendChild(tr)});
      t2.append(el("caption","sr",dg.date?"Count for "+nice(dg.date,{day:"numeric",month:"long"}):"Latest count"),b2);p.textContent="";p.appendChild(t2);
    }
  }

  // ---------- track record ----------
  function track(t){
    var body=$("tr-list"),acts=(t&&t.calls||[]).filter(function(c){return verdict(c)==="act"&&!c.wrong}),seen={};
    var done=acts.filter(function(c){var k=c.symbol+istDay(c.time)+c.call;if(c.r1==null||c.r5==null||seen[k])return false;seen[k]=1;return true}).slice(0,6);
    body.textContent="";
    if(!done.length){var r0=el("tr"),c0=el("td",null,"The next results appear after the market closes.");c0.colSpan=4;r0.appendChild(c0);body.appendChild(r0);return}
    function move(v){return v==null?el("td","small","Not yet"):el("td","n "+(v>0?"up":v<0?"down":""),(v>0?"+":v<0?"\u2212":"")+Math.abs(v).toFixed(2)+"%")}
    done.forEach(function(c){
      var up=c.dir==="up",r=el("tr");
r.append(el("td",null,name(c.symbol)),el("td",null,up?"\u25b2 Up":"\u25bc Down"),move(c.r1),move(c.r5));
      body.appendChild(r);
    });
    var cur=acts.filter(function(c){return istDay(c.time)>="2026-11-20"&&c.hit1!=null}),hit=cur.filter(function(c){return c.hit1}).length,s=t.summary||{};
    $("tr-since").textContent=(cur.length>=20?"Since 20 November, "+hit+" of "+cur.length+" Act verdicts moved the way we expected by the next close. ":"")+(s.calls?num(s.calls)+" verdicts are on file since "+nice(s.since||"2026-10-26",{day:"numeric",month:"long"})+". ":"")+"A verdict tells you what to read first. It is not a price forecast.";
  }

  // ---------- your stocks ----------
  var held=[],holdList=$("hold-list"),list=$("feedlist"),scope="all",query="",openId=null,fb={};
  try{held=JSON.parse(store("pe_hold")||"[]")||[]}catch(e){}
  try{fb=JSON.parse(store("pe_fb")||"{}")||{}}catch(e){}
  function has(s){return held.some(function(h){return h.s===s})}
  function add(l){l.forEach(function(h){var o=held.filter(function(x){return x.s===h.s})[0];if(o){if(h.q)o.q=h.q}else held.push({s:h.s,q:h.q||null})});saved();setScope("mine")}
  function saved(){store("pe_hold",JSON.stringify(held));holds()}
  function holds(){
    holdList.textContent="";
    if(!held.length)holdList.appendChild(el("li","empty","The companies you add appear here."));
    held.forEach(function(h){
      var li=el("li"),x=el("button","lk","Remove"),n=ITEMS.filter(function(i){return i.co.indexOf(h.s)>=0}).length;x.type="button";x.setAttribute("aria-label","Remove "+name(h.s));
      x.onclick=function(){held=held.filter(function(o){return o!==h});saved();feed()};
      li.append(el("b",null,name(h.s)),el("span","small",n?n+(n===1?" headline":" headlines"):"No news"),x);holdList.appendChild(li);
    });
  }
  function setScope(s){scope=s;openId=null;Array.prototype.forEach.call(document.querySelectorAll("[data-s]"),function(b){b.setAttribute("aria-pressed",String(b.dataset.s===s))});feed()}
  Array.prototype.forEach.call(document.querySelectorAll("[data-s]"),function(b){b.onclick=function(){setScope(b.dataset.s)}});
  $("q").addEventListener("input",function(e){query=e.target.value.trim().toLowerCase();feed()});
  function mine(x){return x.co.some(has)}
  function feed(){
    if(!ITEMS.length)return;
    var l=ITEMS.filter(function(x){return scope==="all"||mine(x)});
    if(query)l=l.filter(function(x){var h=(x.headline+" "+(x.plain||"")+" "+x.co.join(" ")+" "+x.co.map(name).join(" ")).toLowerCase();return query.split(/\s+/).every(function(w){return h.indexOf(w)>=0})});
    var all=l.length;
    if(scope==="all"&&!query)l=top(l.filter(function(x){return x.day===dayDate&&x.co.length}),5).concat(l.filter(function(x){return verdict(x)==="ignore"&&x.plain&&who(x)}).slice(0,2));
    l=l.slice(0,8);list.textContent="";
    if(!l.length){
      var e=el("li","none");
      if(query)e.append(el("b",null,"Nothing matches \u201c"+query+"\u201d"),document.createTextNode("Try a company name, like Infosys."));
      else if(!held.length)e.append(el("b",null,"Add a company to begin"),document.createTextNode("Search for one you own, or use the example list."));
      else e.append(el("b",null,"No news on your stocks today"),document.createTextNode("Nothing needs your attention. That is a good day."));
      list.appendChild(e);
    }
    l.forEach(function(x){
      var o=openId===x.id,v=verdict(x),li=el("li",v==="ignore"?"ig":""),b=el("button","rb"),h=el("span","h"),w=who(x);b.type="button";b.setAttribute("aria-expanded",String(o));
      if(w)h.appendChild(el("span","co",w));
      h.appendChild(document.createTextNode(line(x)));
      b.append(el("span","t n",x.day===dayDate?hhmm(x.time):nice(x.day,{day:"numeric",month:"short"})),el("span","vd "+v,WORD[v]),h);
      b.onclick=function(){openId=o?null:x.id;feed()};li.appendChild(b);
      if(o){
        var d=el("div","det"),p=el("p"),f=el("div","fb");p.append(el("b",null,"Why: "),document.createTextNode(why(x)));d.appendChild(p);
        if(x.check){var c=el("p");c.append(el("b",null,"What to check: "),document.createTextNode(x.check));d.appendChild(c)}
        if(x.url){var s=el("p");s.appendChild(link(x,"Read it at "+srcName(x).replace(/^NSE filing$/,"NSE")));d.appendChild(s)}
        f.appendChild(document.createTextNode(fb[x.id]?"Thanks, noted.":"Was this verdict right?"));
        [["agree","Yes"],["disagree","No"]].forEach(function(k){var t=el("button","lk",k[1]);t.type="button";t.setAttribute("aria-pressed",String(fb[x.id]===k[0]));t.onclick=function(){if(fb[x.id]===k[0])delete fb[x.id];else fb[x.id]=k[0];store("pe_fb",JSON.stringify(fb));feed()};f.appendChild(t)});
        d.appendChild(f);li.appendChild(d);
      }
      list.appendChild(li);
    });
    $("stat").textContent=scope==="mine"&&held.length&&!query?all+" of "+num(ITEMS.length)+" headlines are about your stocks."+(all>8?" The terminal shows them all.":""):query?all+(all===1?" headline matches.":" headlines match."):"The most important of "+num(ITEMS.length)+" headlines, and two we set aside. The terminal shows them all.";
  }
  var pick=window.PulsePick&&PulsePick.create({placeholder:"Company name or symbol",held:has,button:"Add to your stocks",onAdd:function(l){add(l);pick.redraw()}});
  if(pick)$("hold-pick").appendChild(pick.el);
  $("hold-ex").onclick=function(){
    var n={};DAY.forEach(function(x){x.co.forEach(function(s){n[s]=(n[s]||0)+1+x.imp/50})});
    var l=Object.keys(n).sort(function(a,b){return n[b]-n[a]}).slice(0,3);["HDFCBANK","TCS"].forEach(function(s){if(l.indexOf(s)<0&&l.length<5)l.push(s)});
    add(l.map(function(s){return {s:s}}));if(pick)pick.redraw();
  };
  var msg=$("imp-msg"),file=$("hold-file"),wl=$("wl");
  function say(t,bad){msg.textContent=t;msg.className="small"+(bad?" err":"")}
  function csvRows(text){
    var rows=[],row=[],cell="",q=false;
    for(var i=0;i<text.length;i++){
      var ch=text[i];
      if(q){if(ch==='"'){if(text[i+1]==='"'){cell+='"';i++}else q=false}else cell+=ch}
      else if(ch==='"')q=true;
      else if(ch===","||ch==="\t"){row.push(cell);cell=""}
      else if(ch==="\n"||ch==="\r"){if(ch==="\r"&&text[i+1]==="\n")i++;row.push(cell);rows.push(row);row=[];cell=""}
      else cell+=ch;
    }
    if(cell||row.length){row.push(cell);rows.push(row)}
    return rows;
  }
  function fromCsv(text){
    var rows=csvRows(text.replace(/^\ufeff/,"")),symRe=/^(instrument|symbol|trading ?symbol|stock symbol|scrip|ticker|nse symbol)$/,qtyRe=/^(qty\.?|quantity|quantity available|net qty|shares|holdings?)$/;
    for(var r=0;r<Math.min(rows.length,25);r++){
      var hdr=rows[r].map(function(c){return c.trim().toLowerCase()}),si=hdr.findIndex(function(c){return symRe.test(c)}),qi=hdr.findIndex(function(c){return qtyRe.test(c)});
      if(si<0)continue;
      var out=[];
      rows.slice(r+1).forEach(function(cells){
        var sym=(cells[si]||"").trim().toUpperCase().replace(/\.(NS|BO)$|-(EQ|BE)$/,""),q=qi>=0?parseFloat(String(cells[qi]||"").replace(/,/g,"")):NaN;
        if(/^[A-Z0-9][A-Z0-9&\-]{0,19}$/.test(sym)&&/[A-Z]/.test(sym))out.push({s:sym,q:isFinite(q)&&q>0?Math.round(q):null});
      });
      return out;
    }
    return null;
  }
  function importFile(f){
    if(!f)return;
    if(!/\.csv$/i.test(f.name)&&f.type!=="text/csv"){say("That file isn't a CSV. In your broker's app, download your holdings as CSV and try again.",1);return}
    var rd=new FileReader();
    rd.onload=function(){
      var got=fromCsv(String(rd.result||""));
      if(!got||!got.length){say("We couldn't find a symbol column in "+f.name+". It needs a heading like Symbol or Instrument.",1);return}
      add(got);if(pick)pick.redraw();say("Added "+got.length+(got.length===1?" stock":" stocks")+" from "+f.name+".");
    };
    rd.readAsText(f);
  }
  $("hold-imp").onclick=function(){file.click()};
  file.onchange=function(){importFile(file.files[0]);file.value=""};
  ["dragenter","dragover"].forEach(function(t){wl.addEventListener(t,function(e){if(e.dataTransfer&&Array.prototype.indexOf.call(e.dataTransfer.types,"Files")>=0){e.preventDefault();wl.classList.add("drag")}})});
  wl.addEventListener("dragleave",function(e){if(!wl.contains(e.relatedTarget))wl.classList.remove("drag")});
  wl.addEventListener("drop",function(e){wl.classList.remove("drag");if(e.dataTransfer&&e.dataTransfer.files.length){e.preventDefault();importFile(e.dataTransfer.files[0])}});

  // ---------- load ----------
  function none(){return null}
  Promise.all([getJson("data/feed.json").catch(function(){return getJson("data/feed.sample.json")}).catch(none),getJson("data/premarket.json").catch(none),getJson("data/track.json").catch(none),getJson("data/universe.json").catch(none)]).then(function(r){
    (r[3]&&r[3].stocks||[]).forEach(function(s){NAMES[s.symbol]=short(s.name)});
    ITEMS=(r[0]&&r[0].items||[]).filter(function(x){return x&&x.headline&&!isNaN(new Date(x.time))}).map(function(x,i){
      x.id=String(x.id||"i"+i);x.ts=Date.parse(x.time);x.day=istDay(x.time);x.m=mins(x.time);x.imp=Number(x.impact)||0;
      x.co=(Array.isArray(x.tickers)?x.tickers:[]).map(function(t){return String(t&&typeof t==="object"?t.symbol||"":t).toUpperCase()}).filter(Boolean);
      if(!/^https?:\/\//.test(x.url||""))x.url="";
      return x;
    }).sort(function(a,b){return b.ts-a.ts});
    if(ITEMS.length){chooseDay();picks();caption();drawPulse(true);read(tallest(DAY.filter(inFocus),1)[0]);examples();theDay(r[1],r[0].digest);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){drawPulse(true)})}
    else $("pl-tx").textContent="Today's news couldn't be loaded. Refresh the page to try again.";
    track(r[2]);holds();setScope(held.length?"mine":"all");
  });
  holds();

  // member reviews (data/reviews.json): shown only once there are at least 3 real ones
  getJson("data/reviews.json").then(function(d){
    var rs=(d&&Array.isArray(d.reviews)?d.reviews:[]).filter(function(x){return x&&x.text&&x.name&&x.rating>=1&&x.rating<=5});
    if(rs.length<3)return;
    rs.sort(function(a,b){return String(b.date||"").localeCompare(String(a.date||""))});
    var t=(rs.reduce(function(s,x){return s+x.rating},0)/rs.length).toFixed(1)+" out of 5, from "+rs.length+" members";
    $("rv-avg").textContent=t+".";
    rs.slice(0,6).forEach(function(x){var f=el("figure"),c=el("figcaption");c.append(el("b",null,x.name),document.createTextNode([x.role,x.place].filter(Boolean).map(function(v){return ", "+v}).join("")+". "+x.rating+" out of 5."));f.append(el("blockquote",null,x.text),c);$("rv-list").appendChild(f)});
    $("reviews").hidden=false;
    var l=$("rv-line"),a=el("a",null,"Read their reviews");a.href="#reviews";l.append(document.createTextNode(t+". "),a);l.hidden=false;
  }).catch(function(){});

  // email updates
  var mf=$("mail-f"),mn=$("mail-note");
  mf.addEventListener("submit",function(e){
    e.preventDefault();
    var inp=$("mail-in"),email=inp.value.trim().toLowerCase(),b=mf.querySelector("button");
    function note(t){mn.textContent=t}
    if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)){note("Enter a full email address, like you@email.com.");inp.focus();return}
    function ok(){note("Subscribed. We'll write to "+email+".");inp.value=""}
    if(mf.querySelector("[name=_gotcha]").value){ok();return}
    b.disabled=true;note("Saving\u2026");
    fetch(FORM,{method:"POST",headers:{"Content-Type":"application/json",Accept:"application/json"},body:JSON.stringify({email:email,source:"cta",_subject:"New PulsEdge subscriber"})})
      .then(function(r){if(!r.ok)throw 0;ok()}).catch(function(){note("That didn't save. Check your connection and try again.")}).then(function(){b.disabled=false});
  });
})();
