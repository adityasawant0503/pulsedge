// Shared by the personal pages: onboard.html (the form), my-page.html (the client's page) and client-book.html
// (the client list and the monthly call sheet).
//
// There is no server. A client's answers travel inside their own link, after the # sign, which browsers never send to
// any website; the client book keeps its list in the browser it is used on. The news and prices come from data/stocks.json
// (pulsedge-bot/personal.py), the same file for everyone.
window.PE=(function(){
  "use strict";
  var P={WA:"918073708940"},data=null;
  P.el=function(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e};
  P.get=function(k,d){try{var v=JSON.parse(localStorage.getItem(k));return v==null?d:v}catch(e){return d}};
  P.put=function(k,v){try{if(v==null)localStorage.removeItem(k);else localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}};

  // ---------- the link ----------
  // n name, s shares, f sectors followed, big 1 = big news only, how WhatsApp|Phone|Email, when, wk week of the month
  // for the call, q what they want explained, id, on the date they joined
  P.enc=function(c){
    var b=new TextEncoder().encode(JSON.stringify(c)),s="";b.forEach(function(x){s+=String.fromCharCode(x)});
    return btoa(s).replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/,"");
  };
  P.dec=function(t){
    try{
      t=String(t||"").replace(/-/g,"+").replace(/_/g,"/");while(t.length%4)t+="=";
      var b=atob(t),u=new Uint8Array(b.length);for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);
      return P.clean(JSON.parse(new TextDecoder().decode(u)));
    }catch(e){return null}
  };
  function list(a,n,len){return (Array.isArray(a)?a:[]).filter(function(x){return typeof x==="string"&&x}).map(function(x){return x.slice(0,len)}).filter(function(x,i,l){return l.indexOf(x)===i}).slice(0,n)}
  function str(x,n){return String(x==null?"":x).replace(/[\u0000-\u001f]+/g," ").trim().slice(0,n)}
  P.clean=function(c){
    if(!c||typeof c!=="object")return null;
    var out={id:str(c.id,16).replace(/[^\w-]/g,"")||P.id(),n:str(c.n,40),s:list(c.s,60,20),f:list(c.f,20,60),how:str(c.how,12),when:str(c.when,12),wk:Math.min(4,Math.max(1,+c.wk||1)),q:str(c.q,240),on:/^\d{4}-\d\d-\d\d$/.test(c.on)?c.on:P.today()};
    if(c.big)out.big=1;
    return out.n&&out.s.length?out:null;
  };
  P.id=function(){var a=new Uint8Array(6);crypto.getRandomValues(a);return Array.prototype.map.call(a,function(x){return ("0"+x.toString(16)).slice(-2)}).join("")};
  P.url=function(c){return new URL("my-page.html",location.href).href.split("#")[0]+"#c="+P.enc(c)};
  P.fromUrl=function(u){var m=/[#&]c=([A-Za-z0-9_-]+)/.exec(String(u||""));return m?P.dec(m[1]):null};
  P.wa=function(text,phone){return "https://wa.me/"+(phone||P.WA)+"?text="+encodeURIComponent(text)};
  P.phone=function(p){var d=String(p||"").replace(/\D/g,"").replace(/^0+/,"");return d.length===10?"91"+d:d.length>10&&d.length<16?d:""};

  // ---------- dates (all IST) ----------
  function ist(){var d=new Date(Date.now()+(330+new Date().getTimezoneOffset())*60000);return d}
  function ymd(d){return d.getFullYear()+"-"+("0"+(d.getMonth()+1)).slice(-2)+"-"+("0"+d.getDate()).slice(-2)}
  function dt(s){var p=s.slice(0,10).split("-");return new Date(+p[0],+p[1]-1,+p[2])}
  P.today=function(){return ymd(ist())};
  P.add=function(s,n){var d=dt(s);d.setDate(d.getDate()+n);return ymd(d)};
  P.nice=function(s,o){return dt(s).toLocaleDateString("en-IN",o||{day:"numeric",month:"short"})};
  P.long=function(s){return P.nice(s,{weekday:"long",day:"numeric",month:"long"})};
  P.month=function(s){return P.nice(s,{month:"long",year:"numeric"})};
  // the first weekday of the chosen week of a month: week 1 starts on the 1st, week 2 on the 8th...
  function callDay(y,m,wk){var d=new Date(y,m,1+(wk-1)*7);while(d.getDay()===0||d.getDay()===6)d.setDate(d.getDate()+1);return ymd(d)}
  P.nextCall=function(c,last){
    var t=dt(P.today()),y=t.getFullYear(),m=t.getMonth(),d=callDay(y,m,c.wk);
    var done=last&&last.slice(0,7)===ymd(t).slice(0,7);
    if(done||(!last&&P.add(d,6)<P.today()))d=callDay(y,m+1,c.wk);
    return d;
  };

  // ---------- numbers ----------
  P.rs=function(v){return v==null?"":"₹"+v.toLocaleString("en-IN",{minimumFractionDigits:v<1000?2:0,maximumFractionDigits:v<1000?2:0})};
  P.pct=function(v){return v==null?"no price":(v>0?"+":v<0?"−":"")+Math.abs(v).toFixed(1)+"%"};
  P.moved=function(v){return v==null?"":Math.abs(v)<.05?"Unchanged":(v>0?"Up ":"Down ")+Math.abs(v).toFixed(1)+"%"};
  P.cls=function(v){return v==null||Math.abs(v)<.05?"":v>0?"up":"down"};
  function last(a){for(var i=a.length-1;i>=0;i--)if(a[i]!=null)return i;return -1}
  function chg(a,i,j){return i>=0&&j>=0&&a[i]!=null&&a[j]!=null?(a[j]/a[i]-1)*100:null}

  // ---------- data ----------
  P.load=function(){
    if(data)return data;
    function j(u){return fetch(u,{cache:"no-store"}).then(function(r){if(!r.ok)throw new Error(u);return r.json()})}
    return data=Promise.all([j("data/stocks.json"),j("data/events.json").catch(function(){return {events:[]}})]).then(function(r){
      P.d=r[0];P.ev=(r[1].events||[]).filter(function(e){return e.s});P.days=P.d.days;
      P.keep={};Object.keys(P.d.s).forEach(function(k){P.keep[k]=1});
      return P;
    });
  };
  P.name=function(s){return P.d.s[s]?P.d.s[s][0]:s};
  P.sector=function(s){return P.d.s[s]?P.d.s[s][1]:""};
  P.asOf=function(){return P.days[P.days.length-1]};
  // index of the last session on or before a date
  function at(day){var k=-1;for(var i=0;i<P.days.length&&P.days[i]<=day;i++)k=i;return k}
  // the first session that closed after a story came out, and how the share moved that day and since
  P.after=function(sym,t){
    var px=P.d.s[sym]&&P.d.s[sym][2];if(!px)return {};
    var day=t.slice(0,10),i=0;while(i<P.days.length&&(P.days[i]<day||(P.days[i]===day&&t.slice(11,16)>"15:30")))i++;
    if(i>=P.days.length||i<1)return {};
    return {day:P.days[i],on:chg(px,i-1,i),since:i<last(px)?chg(px,i,last(px)):null};
  };
  // everything the pages say about one share, from its closes
  P.stats=function(sym,from){
    var r=P.d.s[sym];if(!r)return null;
    var px=r[2],j=last(px);if(j<0)return {px:px,last:null};
    var i=at(from||P.add(P.asOf(),-30));while(i>=0&&i<j&&px[i]==null)i++;
    if(i<0||px[i]==null||i>=j)i=-1;
    var seen=px.filter(function(v){return v!=null}),hi=Math.max.apply(null,seen),lo=Math.min.apply(null,seen),mv=[],k;
    for(k=1;k<=j;k++){var c=chg(px,k-1,k);if(c!=null)mv.push(Math.abs(c))}
    var peers=Object.keys(P.d.s).filter(function(s){return P.d.s[s][1]===r[1]&&s!==sym}).map(function(s){return chg(P.d.s[s][2],i,j)}).filter(function(v){return v!=null}).sort(function(a,b){return a-b});
    return {px:px,last:px[j],day:P.days[j],mon:i<0?null:chg(px,i,j),from:i<0?null:P.days[i],wk:j>=5?chg(px,j-5,j):null,nifty:i<0?null:chg(P.d.nifty,i,j),
      hi:hi,lo:lo,usual:mv.length?mv.reduce(function(a,b){return a+b},0)/mv.length:null,sector:peers.length>4&&i>=0?peers[Math.floor(peers.length/2)]:null};
  };
  P.news=function(syms,o){
    o=o||{};var from=o.from||P.add(P.today(),-30);
    return P.d.news.filter(function(r){return r.t.slice(0,10)>=from&&(!o.big||r.b)&&r.s.some(function(s){return syms.indexOf(s)>=0})});
  };
  P.few=function(list,syms,k){var n={};return list.filter(function(r){var s=r.s.filter(function(x){return syms.indexOf(x)>=0})[0];n[s]=(n[s]||0)+1;return n[s]<=k})};
  P.dates=function(syms,n){
    var a=P.today(),b=P.add(a,n||30);
    return P.ev.filter(function(e){return syms.indexOf(e.s)>=0&&e.d>=a&&e.d<=b}).sort(function(x,y){return x.d<y.d?-1:x.d>y.d?1:x.s<y.s?-1:1});
  };
  P.what=function(e){var t=e.t.replace(/^Ex-date: /,"").replace(/ \(board meeting\)/,"");return e.k==="ex"?t.replace(" - "," of ")+", for those who own the share before this date":t};
  var PLACES={};"India Indian Gujarat Maharashtra Rajasthan Karnataka Telangana Kerala Odisha Punjab Haryana Bihar Assam Mumbai Delhi Bengaluru Chennai Hyderabad Kolkata Pune Ahmedabad Kanpur Goa Bangladesh Japan China Russia Russian Venezuela Venezuelan Europe European Germany France Singapore Dubai America American Africa Vietnam Korea Trump Middle East January February March April June July August September October November December".split(" ").forEach(function(x){if(x!=="Middle"&&x!=="East")PLACES[x.toLowerCase()]=x});
  // a headline without the capitals, and without repeating the company's own name in front
  P.head=function(r,sym){
    var h=window.calm?calm(r.h,P.keep):r.h;
    if(h!==r.h){          // it was all capitals: give names and places theirs back
      var w={};r.s.concat(sym||[]).forEach(function(x){P.name(x).split(" ").forEach(function(y){if(y.length>2)w[y.toLowerCase()]=y})});
      h=h.replace(/[A-Za-z]{3,}/g,function(x){var k=x.toLowerCase();return w[k]&&(x!==k||w[k]!==x)?w[k]:PLACES[k]||x})
        .replace(/\b(jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec)(?= \d)/g,function(x){return x.charAt(0).toUpperCase()+x.slice(1)}).replace(/\bIT(?= (?:is|was|has|had|will|may|can|would|says)\b)/g,"it");
    }
    var m=/^([^:]{2,70}):\s+(.{12,})$/.exec(h);
    if(m&&sym){
      var a=m[1].toLowerCase().replace(/[^a-z0-9]+/g," ").trim(),b=(P.name(sym)+" "+sym).toLowerCase().replace(/[^a-z0-9]+/g," ");
      if(b.indexOf(a.split(" ")[0])>=0){h=m[2].replace(/^(co|company)[ .:]+(?=\w)/i,"");h=h.charAt(0).toUpperCase()+h.slice(1)}
    }
    return h;
  };
  // "Maruti Suzuki India: price rise from January", but not "Maruti Suzuki India: Maruti Suzuki shares fall"
  P.titled=function(r,sym){var h=P.head(r,sym),f=P.name(sym).split(" ")[0].toLowerCase();return h.toLowerCase().indexOf(f)===0?h:P.name(sym)+": "+h};
  P.link=function(r){return /^https?:\/\//.test(r.u||"")?r.u:""};

  // ---------- charts ----------
  var NS="http://www.w3.org/2000/svg";
  function s(tag,at,txt){var e=document.createElementNS(NS,tag);for(var k in at)e.setAttribute(k,at[k]);if(txt!=null)e.textContent=txt;return e}
  P.svg=s;
  P.spark=function(px,w,h){
    w=w||120;h=h||34;var v=px.slice(-22),ok=v.filter(function(x){return x!=null}),g=s("svg",{viewBox:"0 0 "+w+" "+h,width:w,height:h,"aria-hidden":"true","class":"spark"});
    if(ok.length<2)return g;
    var a=Math.min.apply(null,ok),b=Math.max.apply(null,ok),d="",pen="M",x,y;
    v.forEach(function(p,i){if(p==null)return;x=4+i/(v.length-1)*(w-10);y=h-5-(b===a?.5:(p-a)/(b-a))*(h-10);d+=pen+x.toFixed(1)+" "+y.toFixed(1);pen="L"});
    g.append(s("path",{d:d,fill:"none",stroke:"var(--ink)","stroke-width":"1.75","stroke-linejoin":"round","stroke-linecap":"round"}),s("circle",{cx:x,cy:y,r:3.5,fill:"var(--acc)"}));
    return g;
  };
  // round axis steps
  P.ticks=function(a,b,n){
    var span=b-a||1,raw=span/(n||4),p=Math.pow(10,Math.floor(Math.log10(raw))),st=[1,2,2.5,5,10].map(function(m){return m*p}).filter(function(x){return x>=raw})[0],out=[];
    for(var v=Math.ceil(a/st)*st;v<=b+st*1e-6;v+=st)out.push(+v.toFixed(10));return out;
  };
  // lines over a shared x: {x:[labels], lines:[{name, v:[...], color, wide}], dots:[{i, line, tip}], fmt, axis, tip(i)}
  P.lines=function(box,o){
    box.textContent="";box.classList.add("lc");
    var W=Math.max(280,box.clientWidth||640),H=o.h||(W<520?220:270),L=o.left||58,R=o.right==null?96:o.right,T=12,B=30,n=o.x.length,all=[];
    if(o.legend)R=8;else if(W<520)R=Math.min(R,74);
    o.lines.forEach(function(l){l.v.forEach(function(v){if(v!=null)all.push(v)})});if(!all.length)return;
    var lo=o.zero?Math.min(0,Math.min.apply(null,all)):Math.min.apply(null,all),hi=Math.max.apply(null,all),pad=(hi-lo||1)*.06;if(!o.zero)lo-=pad;hi+=pad;
    function X(i){return L+(n>1?i/(n-1):0)*(W-L-R)}function Y(v){return T+(1-(v-lo)/(hi-lo))*(H-T-B)}
    var g=s("svg",{viewBox:"0 0 "+W+" "+H,width:"100%",height:H,role:"img","aria-label":o.label||""});
    P.ticks(lo,hi,4).forEach(function(v){g.append(s("line",{x1:L,x2:W-R,y1:Y(v),y2:Y(v),stroke:"var(--line)","stroke-width":1}),s("text",{x:L-8,y:Y(v)+5,"text-anchor":"end","class":"ax"},(o.axis||o.fmt)(v)))});
    var k=W<520?3:5,step=Math.max(1,Math.ceil((n-1)/(k-1||1))),at=[];for(var q=0;q<n;q+=step)at.push(q);
    if(n>1&&at[at.length-1]!==n-1){if(n-1-at[at.length-1]<step*.7)at.pop();at.push(n-1)}
    at.forEach(function(i,z){g.append(s("text",{x:X(i),y:H-8,"text-anchor":z===0?"start":z===at.length-1?"end":"middle","class":"ax"},o.x[i]))});
    var ends=[];
    o.lines.forEach(function(l){
      var d="",pen="M",e=-1;l.v.forEach(function(v,i){if(v==null){pen="M";return}d+=pen+X(i).toFixed(1)+" "+Y(v).toFixed(1);pen="L";e=i});
      g.append(s("path",{d:d,fill:"none",stroke:l.color,"stroke-width":2,"stroke-linejoin":"round","stroke-linecap":"round"}));
      if(e>=0)ends.push({l:l,y:Y(l.v[e]),x:X(e)});
    });
    (o.dots||[]).forEach(function(p){var v=o.lines[0].v[p.i];if(v!=null)g.append(s("circle",{cx:X(p.i),cy:Y(v),r:5,fill:"var(--acc)",stroke:"var(--bg)","stroke-width":2}))});
    // names at the line ends, kept apart
    ends.sort(function(a,b){return a.y-b.y});for(var z=1;z<ends.length;z++)if(ends[z].y2==null)ends[z].y2=Math.max(ends[z].y,(ends[z-1].y2==null?ends[z-1].y:ends[z-1].y2)+19);
    ends.forEach(function(e){g.append(s("circle",{cx:e.x,cy:e.y,r:4,fill:e.l.color,stroke:"var(--bg)","stroke-width":2}),o.legend?"":s("text",{x:e.x+10,y:(e.y2==null?e.y:e.y2)+5,"class":"en"},e.l.end||e.l.name))});
    var cur=s("line",{y1:T,y2:H-B,stroke:"var(--mute)","stroke-width":1,visibility:"hidden"}),hit=s("rect",{x:L-6,y:0,width:W-L-R+12,height:H,fill:"transparent"});g.append(cur,hit);
    var tip=P.el("div","tip");tip.hidden=true;
    if(o.legend){var lg=P.el("p","lg");o.lines.forEach(function(l){var i=P.el("i");i.style.background=l.color;var z=P.el("span");z.append(i,l.name);lg.append(z)});box.append(lg)}
    var hold=P.el("div");hold.style.position="relative";hold.append(g,tip);box.append(hold);
    function show(ev){
      var r=g.getBoundingClientRect(),i=Math.max(0,Math.min(n-1,Math.round((ev.clientX-r.left-L)/(W-L-R)*(n-1))));
      cur.setAttribute("x1",X(i));cur.setAttribute("x2",X(i));cur.setAttribute("visibility","visible");
      tip.textContent="";tip.append(P.el("b",null,o.long?o.long[i]:o.x[i]));
      o.lines.forEach(function(l){if(l.v[i]==null)return;var row=P.el("span"),sw=P.el("i");sw.style.background=l.color;row.append(sw,document.createTextNode(l.name+" "+(o.full||o.fmt)(l.v[i])));tip.append(row)});
      (o.dots||[]).filter(function(p){return p.i===i}).slice(0,2).forEach(function(p){tip.append(P.el("em",null,p.tip))});
      tip.hidden=false;var w=tip.offsetWidth;tip.style.left=Math.max(0,Math.min(W-w,X(i)+(X(i)+w+16>W?-w-12:12)))+"px";
    }
    function hide(){tip.hidden=true;cur.setAttribute("visibility","hidden")}
    hit.addEventListener("pointermove",show);hit.addEventListener("pointerdown",show);hit.addEventListener("pointerleave",hide);
  };
  // redraw charts when their width changes
  P.onresize=function(f){var w=innerWidth,t;addEventListener("resize",function(){if(innerWidth===w)return;w=innerWidth;clearTimeout(t);t=setTimeout(f,120)})};

  // ---------- words ----------
  P.n=function(k,one,many){return k+" "+(k===1?one:many||one+"s")};
  P.join=function(a){return a.length<2?a.join(""):a.slice(0,-1).join(", ")+" and "+a[a.length-1]};
  P.WEEK=["","first","second","third","fourth"];
  P.NOTE="News and explanations only, not investment advice.";
  P.message=function(c,o){
    var big=P.news(c.s,{from:P.add(P.today(),-7),big:false}).sort(function(a,b){return (b.b||0)-(a.b||0)||!!b.w-!!a.w||(b.m||0)-(a.m||0)});big=P.few(big,c.s,1).slice(0,3);var up=P.dates(c.s,10).slice(0,3),l=["Hi "+c.n+", this week on your shares:",""];
    if(!big.length)l.push("Nothing new worth your time this week.");
    big.forEach(function(r){var sy=r.s.filter(function(x){return c.s.indexOf(x)>=0})[0];l.push("• "+P.titled(r,sy)+" ("+P.nice(r.t)+")")});
    if(up.length){l.push("","Coming up:");up.forEach(function(e){l.push("• "+P.nice(e.d)+": "+P.name(e.s)+", "+e.t.replace(/^Ex-date: /,"ex-date for ").replace(/ \(board meeting\)/,"").replace(/^Results$/,"results"))})}
    l.push("","Your page: "+P.url(c),"",P.NOTE);return l.join("\n");
  };
  return P;
})();
