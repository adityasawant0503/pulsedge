// Shared by the personal pages: onboard.html (the form), my-page.html (the client's page) and client-book.html
// (the client list and the monthly call sheet).
//
// There is no server. A client's answers travel inside their own link, after the # sign, which browsers never send to
// any website; the client book keeps its list in the browser it is used on. The news and prices come from data/stocks.json
// (pulsedge-bot/personal.py), the same file for everyone.
window.PE=(function(){
  "use strict";
  var P={WA:"918073708940"},data=null;
  P.firm=null;if(window.FM)FM.ready.then(function(f){if(f){P.firm=f;P.WA=f.wa}});
  P.el=function(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e};
  P.get=function(k,d){try{var v=JSON.parse(localStorage.getItem(k));return v==null?d:v}catch(e){return d}};
  P.put=function(k,v){try{if(v==null)localStorage.removeItem(k);else localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}};

  // ---------- the link ----------
  // n name, s shares, f sectors followed, big 1 = big news only, how WhatsApp|Phone|Email, when, wk week of the month
  // for the call, q what they want explained, id, on the date they joined
  P.enc=function(c){
    var b=new TextEncoder().encode(JSON.stringify(c,function(k,v){return k==="fm"?undefined:v})),s="";b.forEach(function(x){s+=String.fromCharCode(x)});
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
    if(/^[a-z0-9][a-z0-9-]{1,39}$/.test(c.fm||""))out.fm=c.fm;
    return out.n&&out.s.length?out:null;
  };
  P.id=function(){var a=new Uint8Array(6);crypto.getRandomValues(a);return Array.prototype.map.call(a,function(x){return ("0"+x.toString(16)).slice(-2)}).join("")};
  // fm, the adviser firm's code (see firm.js), stays outside the coded part: #f=firm&c=...
  P.hash=function(c){return "#"+(c.fm?"f="+c.fm+"&":"")+"c="+P.enc(c)};
  P.url=function(c){return new URL("my-page.html",location.href).href.split("#")[0]+P.hash(c)};
  P.fromUrl=function(u){u=String(u||"");var m=/[#&]c=([A-Za-z0-9_-]+)/.exec(u),f=/[#&]f=([a-z0-9][a-z0-9-]{1,39})(?=&|$)/.exec(u),c=m?P.dec(m[1]):null;if(c&&f)c.fm=f[1];return c};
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
    return data=Promise.all([j("data/stocks.json"),j("data/events.json").catch(function(){return {events:[]}}),window.FM?FM.ready:null]).then(function(r){
      P.d=r[0];P.ev=(r[1].events||[]).filter(function(e){return e.s});P.days=P.d.days;
      P.keep={};Object.keys(P.d.s).forEach(function(k){P.keep[k]=1});
      var cap={},low={};P.d.news.forEach(function(r){(r.w||"").replace(/([a-z,’']\s+)([A-Za-z][a-z]{2,})\b/g,function(_,a,x){var k=x.toLowerCase();if(x===k)low[k]=1;else cap[k]=x;return _})});
      Object.keys(cap).forEach(function(k){if(!low[k]&&!PLACES[k]&&!COMMON.test(k))PLACES[k]=cap[k]});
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
  var PLACES={};"India Indian Gujarat Maharashtra Rajasthan Karnataka Telangana Kerala Odisha Punjab Haryana Bihar Assam Mumbai Delhi Bengaluru Chennai Hyderabad Kolkata Pune Ahmedabad Kanpur Goa Bangladesh Japan China Russia Russian Venezuela Venezuelan Europe European Germany France Singapore Dubai America American Africa Vietnam Korea Trump Andhra Pradesh Uttar Madhya Himachal Uttarakhand Jharkhand Chhattisgarh Tamil Nadu Trivandrum Kochi Jaipur Lucknow Noida Gurugram Nagpur Surat Vadodara Indore Coimbatore Visakhapatnam Nicobar Saudi Arabia Arabian Israel Canada Australia Brazil Asian Austria Sweden Mexico Nepal Nagar Middle East January February March April June July August September October November December".split(" ").forEach(function(x){if(x!=="Middle"&&x!=="East")PLACES[x.toLowerCase()]=x});
  var COMMON=/^(energy|steel|banks?|technolog|housing|financ|power|industr|green|infra|cement|motors?|pharma|health|life|insurance|capital|foods?|chemical|defen[cs]e|board|government|company|exchange|services?|global|solar|electric|logistics|digital|retail|realty|hotels?|airport|oil|gas|metals?|mining|auto|products?|consumer|international|national|products|investors?|shares?|promoters?)/;
  // a headline without the capitals, and without repeating the company's own name in front
  P.head=function(r,sym){
    var h=window.calm?calm(r.h,P.keep):r.h;
    if(h!==r.h){          // it was all capitals: give names and places theirs back
      var w={};r.s.concat(sym||[]).forEach(function(x){P.name(x).split(" ").forEach(function(y){if(y.length>2&&!COMMON.test(y.toLowerCase()))w[y.toLowerCase()]=y})});
      h=h.replace(/[A-Za-z]{3,}/g,function(x){var k=x.toLowerCase();return w[k]&&(x!==k||w[k]!==x)?w[k]:PLACES[k]||x})
        .replace(/\b(jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec)(?=\.? \d)/g,function(x){return x.charAt(0).toUpperCase()+x.slice(1)}).replace(/\bIT(?= (?:is|was|has|had|will|may|can|would|says)\b)/g,"it");
      P.names=P.names||Object.keys(P.d.s).map(function(k){return P.name(k)}).filter(function(n){return n.length>6}).map(function(n){return [n.toLowerCase(),n]});
      var L=h.toLowerCase();P.names.forEach(function(n){var i=L.indexOf(n[0]);if(i>=0)h=h.slice(0,i)+n[1]+h.slice(i+n[1].length)});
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
  // ---------- why it moved ----------
  // One line of facts under a share: how it moved next to its industry, and the one story worth naming. It never says the
  // story caused the move, and when there is nothing worth naming it says that too.
  // Left out: guesses and opinions, tips, round-ups, price talk with no reason given, stories mainly about another company,
  // and paperwork.
  var TALK=/\?|\b(target|rating|upgrades?|downgrades?|brokerages?|analysts?|technical|chart|breakout|multibagger|buy or sell|should|stocks? to|top picks?|gainers|losers|sensex|nifty|new high|52-week|record high|all-time|market cap|streak|penny|smallcap stock|midcap stock|high-growth|attractive|outlook|valuation|experts?|what's|what investors|here's|why|bullish|bearish|undervalued|rebound|dream run|could|likely|might|may|big development|how news|tomorrow|share price|said to|reportedly|sources|as per|seen|expects?|estimates? of|will continue|interview|in focus|negative|positive|note by|capital -|commentary|turned up|power growth|impact:)\b|[(][-+]ve/i,
    PAPER=/newspaper|trading window|analysts?\/|investor (meet|presentation|call)|earnings call|certificate|duplicate share|\besop|\besps|allotment of|credit rating|record of|general updates?|press release$|postal ballot|scrutini[sz]er|voting result|compliance|reg(ulation)?\.? ?\d+|book closure|board meeting|intimation of|shareholders? meeting|change in |appointment|resignation|cessation|\bsub: |sast|disclosure|business updates?|action\(s\)|strikes\/|amalgamation|updates?$/i,
    STIFF=/^(the (board|notice|sanction|company|exchange)|this is|that |pursuant|pronouncement|revocation|we |in terms|with reference|dear|announcement|completion of the)/i,
    PRICE=/\b(rises?|falls?|jumps?|surges?|slips?|drops?|tanks?|plunges?|climbs?|gains?|soars?|rall(y|ies)|zooms?|crash(es)?|sinks?|slumps?|dips?|vaults?|shares? (are )?(up|down))\b/i,
    SET=[[/^Acquisition$/i,"Told NSE about an acquisition"],[/^Bagging\/Receiving of orders/i,"Told NSE it won an order"],[/^Acquisition \(including/i,"Told NSE about an acquisition"]];
  function person(n){
    n=n.replace(/\b(Private|Pvt|Limited|Ltd)\b\.?/gi,"").replace(/\s+/g," ").trim().replace(/[A-Za-z&.']+/g,function(w){return /^(LLP|LLC|LIC|SBI|HDFC|ICICI|UTI|HSBC|UBS|BNP|DSP|NSE|BSE|I{1,3}|IV|VI{0,2}|XV|PTE|NV|AG|SA|PLC|JP|GQG|ETF|US|UK)$/.test(w)?w:w.charAt(0).toUpperCase()+w.slice(1).toLowerCase()});
    var w=n.split(" "),k=w.indexOf(w[0],1);return (k>1?w.slice(0,k):w.slice(0,6)).join(" ");       // "Goldman Sachs Trust II Goldman Sachs GQG..." is said once
  }
  function one(r,sym){
    var d=/^(?:Bulk|Block) deal: (.+?) (sold|bought) .*\((₹[^)]+)\)$/.exec(r.h),h,cut;
    if(d)return person(d[1])+" "+d[2]+" shares worth "+d[3].replace(/ cr$/," crore");
    h=P.head(r,sym);var pre=/^([^:]{2,60}):\s+(.+)$/.exec(h);if(pre&&h.toLowerCase().indexOf(P.name(sym).toLowerCase())===0)h=pre[2];
    h=h.replace(/^(press\s+|release\b[\s:\-\u2013]*)+/i,"");for(var i=0;i<SET.length;i++)if(SET[i][0].test(h))return SET[i][1];
    cut=r.src==="NSE Announcements"&&r.h.length>=105&&!/[.!)'"]$/.test(r.h);                         // the exchange's own titles stop mid-word
    h=h.split(/\s*(?:;|\|)\s*/)[0].replace(/^.{3,60}? has informed the (stock )?exchanges? (regarding|about|that) /i,"").replace(/^['"\u2018\u201c]+|['"\u2019\u201d.\u2026\s]+$/g,"")
      .replace(/\b(rs\.?|inr) ?(?=\d)/gi,"₹").replace(/(\d) ?cr\b\.?/gi,"$1 crore").replace(/(\d) ?mln\b/gi,"$1 million").replace(/\(?\byoy\b\)?/gi,"from a year earlier").replace(/\bgoi\b/gi,"the government").replace(/\s+-ve\b/g,"");
    if(h.length>120){h=h.slice(0,120);cut=true}
    if(cut)h=h.replace(/[,:(]?\s+\S*$/,"")+"\u2026";
    return h.charAt(0).toUpperCase()+h.slice(1);
  }
  P.story=function(sym){
    var st=P.stats(sym),nm=P.name(sym).toLowerCase().replace(/[^a-z0-9& ]+/g," ").trim().split(" "),key=nm[0].length>3||nm.length<2?nm[0]:nm.slice(0,2).join(" "),dir=st.mon>0?1:-1,best=null;
    function ours(t){t=t.toLowerCase();var a=t.indexOf(key),b=t.indexOf(sym.toLowerCase());return a<0?b:b<0?a:Math.min(a,b)}
    P.news([sym]).forEach(function(r){
      var deal=/^(Bulk|Block) deal:/.test(r.h),pre=/^([^:]{2,60}):\s/.exec(r.h),priced=!deal&&PRICE.test(r.h),at=ours(r.h),txt;
      if((r.m||0)<55||r.s.length>2||(!deal&&(TALK.test(r.src==="RedBox Global India"?r.h.split(/;|\|/)[0]:r.h)||PAPER.test(r.h))))return;
      if(deal?!r.b:at<0||at>40||(pre&&ours(pre[1])<0))return;
      txt=one(r,sym);if(priced&&(at>r.h.search(PRICE)||!/\b(as|after|following|on) (?!huge|heavy|high|shares)/i.test(txt)))return;
      if(STIFF.test(txt)||txt.split(" ").length<4)return;
      var m=P.after(sym,r.t),day=m.on!=null&&st.usual?Math.max(-1.5,Math.min(3,m.on*dir/st.usual)):0,v=r.m+day*8-(priced?6:0)-(deal?12:0)-(r.s.length>1?8:0);
      if(!best||v>best.v)best={v:v,r:r,say:txt};
    });
    return best;
  };
  P.why=function(sym){
    var t=P.stats(sym);if(!t||t.mon==null)return "";
    var a=t.mon,b=t.sector,who="its industry",near=.75,l;
    if(b==null){b=t.nifty;who="the Nifty 50"}
    function side(v){return Math.abs(v)<near?0:v>0?1:-1}
    var x=side(a),y=b==null?null:side(b),verb=x>0?"Rose":"Fell",num=P.pct(b);
    if(y==null)l=x?verb+" "+Math.abs(a).toFixed(1)+"%.":"Little changed.";
    else if(!x)l=y?"Little changed while "+who+" "+(y>0?"rose ":"fell ")+Math.abs(b).toFixed(1)+"%.":"Little changed, like "+who+".";
    else if(!y)l=verb+" while "+who+" was little changed.";
    else if(x!==y)l=verb+" while "+who+" "+(y>0?"rose ":"fell ")+Math.abs(b).toFixed(1)+"%.";
    else if(Math.abs(a-b)<=1.5)l="Moved with "+who+" ("+num+").";
    else l=verb+(Math.abs(a)>Math.abs(b)?" more than ":" less than ")+who+" ("+num+").";
    var s=P.story(sym),all=P.news([sym]),k=all.length;
    if(s)return l+" In the news on "+P.nice(s.r.t)+": "+s.say.replace(/[.]$/,"")+(/\u2026$/.test(s.say)?"":".");
    return l+(!k?" Not in the news.":" In the news "+(k===1?"once":k===2?"twice":k+" times")+(all.some(function(r){return r.b})?".":", nothing big."));
  };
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
