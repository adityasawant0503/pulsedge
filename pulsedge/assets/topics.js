/* PulsEdge topics: the swipe setup after sign-up, and the matching behind the terminal's "For you" tab.
 * A person swipes right on what they want news on and left on what they don't, then adds the shares they own.
 * The choice is kept in this browser (pe_topics) and never sent anywhere.
 *
 * Which stories show (match):
 *  - news on a share they own, always
 *  - news on a topic they follow, unless it is only about industries they skipped
 *  - big news (Act, or importance 60+) that fits no topic at all
 * Act stories left out are counted on the tab, so nothing marked Act goes missing without a word.
 */
(function(root){
  "use strict";
  // s = industry names in universe.json, k = words. Industries are read from the companies a story names, then from its
  // own sector labels, then from its headline. The other topics are kinds of news and read the words alone.
  var T=[
    {id:"banks",n:"Banks and finance",d:"Lenders, insurers, stockbrokers and mutual funds.",co:["HDFCBANK","SBIN","BAJFINANCE"],s:["Financial Services"],
      k:/\b(banks?|banking|nbfcs?|insur\w*|financials?|financial services|lenders?|mutual funds?|brokerage|broking|fintech|microfinance)\b/i},
    {id:"it",n:"IT and software",d:"Software exporters, chips and technology services.",co:["TCS","INFY","HCLTECH"],s:["Information Technology"],
      k:/\b(it|it services|information technology|software|semiconductors?|chips?|technology|tech)\b/i,cs:/\bIT\b|software|semiconductor|technolog/},
    {id:"health",n:"Medicines and hospitals",d:"Drug makers, drug approvals, hospitals and labs.",co:["SUNPHARMA","CIPLA","APOLLOHOSP"],s:["Healthcare"],
      k:/\b(pharma\w*|healthcare|hospitals?|drugs?|usfda|biotech\w*|diagnostics?)\b/i},
    {id:"auto",n:"Cars, bikes and parts",d:"Vehicle makers, monthly sales, electric vehicles and parts.",co:["MARUTI","M&M","BAJAJ-AUTO"],s:["Automobile and Auto Components"],
      k:/\b(autos?|automobiles?|auto (components|ancillaries)|carmakers?|two-wheelers?|tractors?|evs?|electric vehicles?|tyres?)\b/i},
    {id:"energy",n:"Oil, gas and power",d:"Refiners, coal, electricity, solar and wind.",co:["RELIANCE","NTPC","ONGC"],s:["Oil Gas & Consumable Fuels","Power"],
      k:/\b(oil & gas|oil and gas|refin(ers?|ery|eries)|energy|power|electricity|renewables?|solar|wind|coal|natural gas|utilities)\b/i},
    {id:"metals",n:"Metals and mining",d:"Steel, aluminium, copper, zinc and iron ore.",co:["TATASTEEL","HINDALCO","VEDL"],s:["Metals & Mining"],
      k:/\b(metals?|steel|aluminium|copper|zinc|mining|miners?|iron ore)\b/i},
    {id:"brands",n:"Everyday brands and shops",d:"Food, soap, clothes, electronics, restaurants and hotels.",co:["HINDUNILVR","ITC","TITAN"],s:["Fast Moving Consumer Goods","Consumer Durables","Consumer Services","Textiles"],
      k:/\b(fmcg|consumer (goods|durables|services|staples)|consumer|retail|retailers?|textiles?|apparel|hospitality|hotels?|restaurants?|sugar|jewell?ery|e-?commerce|quick commerce)\b/i},
    {id:"build",n:"Property, cement and roads",d:"Housing, cement, and the companies that build roads and bridges.",co:["DLF","ULTRACEMCO","LT"],s:["Realty","Construction","Construction Materials"],
      k:/\b(real ?estate|realty|property|housing|cement|construction|infrastructure|highways?|roads?|epc)\b/i},
    {id:"industry",n:"Defence, railways and factories",d:"Machinery, defence orders, trains, ports and airlines.",co:["HAL","BEL","INDIGO"],s:["Capital Goods","Services"],
      k:/\b(defen[cs]e|railways?|capital goods|engineering|industrials?|manufacturing|cables?|shipping|shipbuild\w*|ports?|logistics|aviation|airlines?|aerospace)\b/i},
    {id:"chem",n:"Chemicals and fertilisers",d:"Speciality chemicals, paints, crop care and fertilisers.",co:["PIDILITIND","SRF","COROMANDEL"],s:["Chemicals"],
      k:/\b(chemicals?|fertili[sz]ers?|agrochemicals?|agri\w*|paints?)\b/i},
    {id:"telecom",n:"Telecom and media",d:"Mobile networks, call and data prices, TV and films.",co:["BHARTIARTL","IDEA","SUNTV"],s:["Telecommunication","Media Entertainment & Publication"],
      k:/\b(telecom\w*|media|entertainment|broadcast\w*|spectrum auction|5g)\b/i},
    {id:"results",kind:1,n:"Results and dividends",d:"Quarterly profits, dividends, bonus shares, splits and buybacks.",
      k:/\b(results?|earnings|quarterly|net profit|profit (rises|falls|jumps|drops|up|down)|revenue|q[1-4]|dividends?|bonus (issue|shares?)|stock split|split|buy-?backs?|record date|corporate action)\b/i},
    {id:"deals",kind:1,n:"Orders, deals and mergers",d:"New contracts, companies buying companies, and big stake sales.",
      k:/\b(orders? (win|worth|from|book|inflow)|wins? .{0,30}orders?|bags?|contracts?|letter of (award|intent)|acqui(re|res|red|sition|sitions)|mergers?|demergers?|m&a|stake|joint venture|takeover|bulk deals?|block deals?|orders)\b/i},
    {id:"economy",kind:1,n:"RBI, budget and economy",d:"Interest rates, inflation, taxes, the rupee and new rules.",sec:["macro"],
      k:/\b(rbi|repo rate|monetary policy|inflation|cpi|wpi|gdp|gst|budget|fiscal|rupee|trade deficit|tariffs?|sebi|finance minist\w+|macro|iip|pmi)\b/i},
    {id:"world",kind:1,n:"World markets and gold",d:"US markets, crude oil, gold, wars and trade.",sec:["global"],
      k:/\b(global(_| )?macro|global|wall street|nasdaq|dow jones|s&p 500|us fed|federal reserve|fomc|opec|brent|crude|gold|silver|treasury yields?|dollar index|china|japan|nikkei|geopolitic\w*)\b/i},
    {id:"traders",kind:1,n:"Market levels and trading",d:"Nifty levels, charts, futures and options, and foreign buying.",
      k:/\b(nifty|sensex|futures|f&o|fno|derivatives?|fiis?|diis?|fpis?|technical (view|outlook|analysis|chart\w*)|support (level|at|near|zone)|resistance|stop-?loss|target price|chart (check|pattern)|key levels|expiry|open interest|intraday|breakout|52-week|stocks? to (buy|watch))\b/i}
  ];
  var BY={};T.forEach(function(t){BY[t.id]=t});

  // topic ids of a story: {ind:[industries], kind:[kinds of news]}. sectorOf maps an NSE symbol to its universe.json industry.
  function of(x,sectorOf){
    var ind=[],kind=[],by={};
    (x.tickers||[]).forEach(function(m){var s=sectorOf(m.symbol||m);if(s)by[s]=1});
    var named=Object.keys(by),labels=(x.sectors||[]).join(" | "),text=[x.headline,x.plain].join(" ");
    T.forEach(function(t){
      if(t.kind){
        if((t.sec||[]).indexOf(x.section)>=0||t.k.test([x.headline,x.plain,x.category].join(" ").replace(/_/g," ")))kind.push(t.id);
      }else if(named.length?t.s.some(function(s){return by[s]}):labels?t.k.test(labels):(t.cs||t.k).test(text))ind.push(t.id);
    });
    return {ind:ind,kind:kind};
  }
  function big(x){return x.call==="buy"||x.call==="sell"||(x.impact||0)>=60}
  function match(x,pick,own,sectorOf){
    if((x.tickers||[]).some(function(m){return own(m.symbol)}))return true;
    var o=of(x,sectorOf),like={},picksInd=false;
    pick.like.forEach(function(id){like[id]=1;if(BY[id]&&!BY[id].kind)picksInd=true});
    var has=function(id){return !!like[id]};
    if(!o.ind.length&&!o.kind.length)return big(x);
    if(o.ind.some(has))return true;
    // a kind they follow, but every industry in it is one they skipped
    if(picksInd&&o.ind.length&&o.ind.every(function(id){return pick.skip.indexOf(id)>=0}))return false;
    return o.kind.some(has);
  }
  function load(){try{var p=JSON.parse(localStorage.getItem("pe_topics")||"null");
    if(p&&Array.isArray(p.like)&&Array.isArray(p.skip))return {like:p.like.filter(function(i){return BY[i]}),skip:p.skip.filter(function(i){return BY[i]})}}catch(e){}return null}
  function save(p){try{localStorage.setItem("pe_topics",JSON.stringify({like:p.like,skip:p.skip}))}catch(e){}}

  // ---------- the swipe setup ----------
  var css=""+
  ".tpd{position:fixed;inset:0;width:100%;height:100%;max-width:none;max-height:none;margin:0;border:0;padding:0;background:var(--blue);color:#fff;overflow:hidden auto;font:400 18px/1.5 var(--font)}"+
  ".tpd::backdrop{background:var(--blue)}.tpd :focus-visible{outline:3px solid #fff;outline-offset:3px}"+
  ".tpw{min-height:100%;width:min(520px,100%);margin:0 auto;box-sizing:border-box;display:flex;flex-direction:column;padding:max(20px,env(safe-area-inset-top,0px)) 20px max(20px,env(safe-area-inset-bottom,0px))}"+
  ".tpt{display:flex;align-items:baseline;justify-content:space-between;gap:16px}"+
  ".tpt h2{font:700 24px/1.1 var(--font);font-stretch:125%;letter-spacing:-.025em;margin:0;text-wrap:balance}"+
  ".tpt span{flex:none;color:var(--on-blue2);font-variant-numeric:tabular-nums}"+
  ".tpk{position:relative;flex:1 1 auto;min-height:380px;max-height:520px;margin:24px 0 8px;touch-action:pan-y}"+
  ".tpc{position:absolute;inset:0;box-sizing:border-box;background:#fff;color:#000;border-radius:8px;padding:28px 26px 24px;display:flex;flex-direction:column;overflow:hidden;user-select:none;-webkit-user-select:none;cursor:grab;will-change:transform}"+
  ".tpc.next{background:#b9b0ff;transform:translateY(10px) scale(.965);cursor:default}.tpc.next>*{visibility:hidden}"+
  ".tpc:active{cursor:grabbing}.tpc.go{transition:transform 260ms cubic-bezier(.3,.6,.4,1)}.tpc.back{transition:transform 220ms cubic-bezier(.2,.8,.3,1)}"+
  ".tpc h3{font:700 clamp(32px,9vw,42px)/1.02 var(--font);font-stretch:125%;letter-spacing:-.032em;margin:0 0 12px;text-wrap:balance}"+
  ".tpc p{margin:0;font-size:19px;line-height:1.4;color:#333}.tpc .co{margin-top:10px;color:#616161;font-size:17px}"+
  ".tpc .eg{margin-top:auto;padding-top:16px;border-top:2px solid #000}.tpc .eg small{display:block;font-size:16px;color:#616161;margin-bottom:4px}"+
  ".tpc .eg b{font-weight:600;font-size:22px;line-height:1.25;letter-spacing:-.01em;color:#000;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}"+
  ".tpc .st{position:absolute;top:50%;margin-top:-10px;padding:10px 16px 7px;border-radius:6px;font:700 24px/1 var(--font);opacity:0;pointer-events:none}"+
  ".tpc .st.y{left:20px;background:var(--blue);color:#fff}.tpc .st.n{right:20px;background:#000;color:#fff}"+
  ".tpl{display:block;width:100%;height:56px;margin:14px 0 16px;overflow:visible}"+
  ".tpl path{fill:none;stroke:#7a6bff;stroke-width:2;stroke-linejoin:round;vector-effect:non-scaling-stroke}.tpl path.y{stroke:#fff;stroke-width:3.5}"+
  ".tpb{display:grid;grid-template-columns:1fr 1fr;gap:12px}"+
  ".tpb button,.tpgo{min-height:56px;border-radius:6px;font:600 19px/1.2 var(--font);padding:4px 18px 2px;cursor:pointer;border:2px solid #fff}"+
  ".tpb .n{background:none;color:#fff}.tpb .y,.tpgo{background:#fff;color:#000}.tpgo{width:100%}"+
  ".tpx{display:flex;justify-content:space-between;gap:16px;margin-top:10px}.tpx button{background:none;border:0;color:#fff;font:600 17px/1.3 var(--font);padding:12px 0;text-decoration:underline;text-underline-offset:.25em;cursor:pointer}.tpx button[disabled]{opacity:.45;cursor:default}"+
  ".tpe{display:grid;gap:18px;align-content:start;padding-top:28px}.tpe h2{font:700 clamp(32px,8vw,44px)/1.02 var(--font);font-stretch:125%;letter-spacing:-.032em;margin:0;text-wrap:balance}"+
  ".tpe h2:focus{outline:none}.tpe>p{margin:0;font-size:19px;line-height:1.45;color:var(--on-blue2)}.tpe>p b{color:#fff}"+
  ".tpe .tpp{background:var(--bg);color:var(--ink);border-radius:8px;padding:20px}.tpe .tpp :focus-visible{outline-color:var(--acc)}.tpe .tph{color:#fff;font-weight:600}"+
  "@media (max-height:700px){.tpk{min-height:330px;margin-top:16px}.tpc{padding:22px 22px 18px}.tpl{height:36px;margin:10px 0}}"+
  "@media (prefers-reduced-motion:reduce){.tpc.go,.tpc.back{transition:none}}";
  function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
  function btn(c,x,f){var b=el("button",c,x);b.type="button";b.onclick=f;return b}

  // o: {example(topic) -> {text,when}|null, name(symbol), picker() -> element|null, held() -> number, count(pick) -> {n,of}, done(pick), closed()}
  function deck(o){
    if(!document.getElementById("tp-css")){var st=el("style");st.id="tp-css";st.textContent=css;document.head.appendChild(st)}
    var d=el("dialog","tpd"),w=el("div","tpw"),ans=[],i=0,busy=false,card=null,calm=matchMedia("(prefers-reduced-motion:reduce)").matches;
    d.setAttribute("aria-label","Set up your news");d.appendChild(w);document.body.appendChild(d);
    var top=el("div","tpt"),ttl=el("h2",null,"What do you want news on?"),num=el("span"),stack=el("div","tpk"),say=el("p","sr");
    say.setAttribute("aria-live","polite");
    var NS="http://www.w3.org/2000/svg",line=document.createElementNS(NS,"svg");line.setAttribute("class","tpl");line.setAttribute("viewBox","0 0 320 56");line.setAttribute("preserveAspectRatio","none");line.setAttribute("aria-hidden","true");
    var no=btn("n","Skip",function(){choose(false)}),yes=btn("y","Show me",function(){choose(true)}),row=el("div","tpb");row.append(no,yes);
    var undo=btn(null,"Go back one",back),fin=btn(null,"Not now",function(){ans.length?end():shut()}),ex=el("div","tpx");ex.append(undo,fin);
    top.append(ttl,num);

    // the pulse line grows as you answer: a spike for each topic you follow, flat for each one you skip
    function pulse(){
      line.textContent="";var gap=320/T.length,b=54;
      function p(dd,c){var e=document.createElementNS(NS,"path");e.setAttribute("d",dd);if(c)e.setAttribute("class",c);line.appendChild(e)}
      p("M0 "+b+"H320");
      ans.forEach(function(a,k){var x=gap*(k+.5),h=a?30+((k*37)%19):5;p("M"+(x-5)+" "+b+"L"+x+" "+(b-h)+"L"+(x+5)+" "+b,a?"y":"")});
    }
    function face(t){
      var c=el("div","tpc"),e=o.example(t);
      c.append(el("h3",null,t.n),el("p",null,t.d));
      if(t.co)c.appendChild(el("p","co","Like "+t.co.slice(0,2).map(o.name).join(", ")+" and "+o.name(t.co[2])));
      if(e){var g=el("div","eg");g.append(el("small",null,e.when),el("b",null,e.text));c.appendChild(g)}
      c.append(el("span","st y","Show me"),el("span","st n","Skip"));
      return c;
    }
    function draw(){
      stack.textContent="";
      if(i+1<T.length)stack.appendChild(el("div","tpc next"));
      card=face(T[i]);stack.appendChild(card);drag(card);
      num.textContent=(i+1)+" of "+T.length;undo.disabled=!i;fin.textContent=i?"Finish here":"Not now";
      say.textContent=T[i].n+". "+T[i].d;pulse();
    }
    function tilt(c,x){
      c.style.transform="translateX("+x+"px) rotate("+x/28+"deg)";
      c.querySelector(".st.y").style.opacity=Math.max(0,Math.min(1,x/80));c.querySelector(".st.n").style.opacity=Math.max(0,Math.min(1,-x/80));
    }
    function drag(c){
      var x0=null,y0=0,x=0,t0=0;
      c.addEventListener("pointerdown",function(e){if(busy||e.button)return;x0=e.clientX;y0=e.clientY;x=0;t0=e.timeStamp;c.classList.remove("back");try{c.setPointerCapture(e.pointerId)}catch(er){}});
      c.addEventListener("pointermove",function(e){if(x0===null)return;x=e.clientX-x0;tilt(c,x)});
      function up(e){
        if(x0===null)return;x0=null;var v=Math.abs(x)/Math.max(1,e.timeStamp-t0);
        if(e.type==="pointerup"&&(Math.abs(x)>90||Math.abs(x)>36&&v>.5))choose(x>0);
        else{c.classList.add("back");tilt(c,0)}
      }
      c.addEventListener("pointerup",up);c.addEventListener("pointercancel",up);
    }
    function choose(y){
      if(busy||i>=T.length)return;busy=true;ans[i]=y;i++;pulse();
      var c=card;c.classList.add("go");tilt(c,(y?1:-1)*(innerWidth/2+420));
      setTimeout(function(){busy=false;i<T.length?draw():end()},calm?0:200);
    }
    function back(){if(busy||!i)return;i--;ans.length=i;draw()}
    function pick(){return {like:T.filter(function(t,k){return ans[k]===true}).map(function(t){return t.id}),skip:T.filter(function(t,k){return ans[k]===false}).map(function(t){return t.id})}}
    function key(e){
      if(!card||!stack.isConnected)return;
      if(e.key==="ArrowRight"){e.preventDefault();choose(true)}else if(e.key==="ArrowLeft"){e.preventDefault();choose(false)}else if(e.key==="Backspace"){e.preventDefault();back()}
    }
    function end(){
      var p=pick(),n=p.like.length;w.textContent="";
      var b=el("div","tpe"),h=el("h2",null,"Now add the shares you own");h.tabIndex=-1;
      b.append(h,el("p",null,n?"You'll follow "+(n===1?"1 topic":n+" topics")+". News on a share you own always shows, even if you skipped its industry.":"You skipped every topic, so your news will be about the shares you add here."));
      var pk=o.picker&&o.picker(tally);if(pk){var box=el("div","tpp");box.appendChild(pk);b.appendChild(box)}
      var c=el("p");c.setAttribute("aria-live","polite");b.appendChild(c);
      function tally(){var q=o.count(p),k=o.held();c.textContent="";c.append(el("b",null,q.n+" of "+q.of+" headlines"),document.createTextNode(" in the feed match "+(k?"your topics and your "+(k===1?"share":k+" shares"):"your topics")+"."));go.textContent=k||n?"See my news":"See all the news"}
      var go=btn("tpgo","See my news",function(){save(p);shut();o.done(p)});
      b.append(go);var r=el("div","tpx");r.append(btn(null,"Change my topics",function(){w.textContent="";build();i=0;ans=[];draw()}));b.appendChild(r);
      w.appendChild(b);tally();h.focus({preventScroll:true});d.scrollTop=0;
    }
    function build(){w.append(top,stack,line,row,ex,say)}
    function shut(){document.removeEventListener("keydown",key);d.close();d.remove();if(o.closed)o.closed()}
    d.addEventListener("cancel",function(e){e.preventDefault();shut()});
    document.addEventListener("keydown",key);
    build();draw();d.showModal();yes.focus({preventScroll:true});
  }

  root.PulseTopics={list:T,of:of,match:match,load:load,save:save,deck:deck};
})(typeof window==="undefined"?globalThis:window);
