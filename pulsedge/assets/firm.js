// The adviser version. A firm's own name, logo, colour and WhatsApp number on the client book, call sheet, client page and
// setup form, when the address carries the firm's code: client-book.html#f=code
//
// Each firm has one small file, firms/<code>.json, made on firm.html and added to the site by PulsEdge. A link carries only
// the code, so nobody can put a firm's name or their own phone number on a page by changing the link. Taking the file away
// switches the firm's pages off. f=preview shows the details typed into firm.html, on that device only.
//
// Loaded in <head>, before the page is drawn.
window.FM=(function(){
  "use strict";
  var F={id:"",d:null},doc=document.documentElement,here=document.currentScript;
  function get(k){try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}}
  function put(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
  function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}

  // ---------- colours ----------
  function rgb(h){return [1,3,5].map(function(i){return parseInt(h.substr(i,2),16)})}
  function hex(a){return "#"+a.map(function(x){return ("0"+Math.round(Math.max(0,Math.min(255,x))).toString(16)).slice(-2)}).join("")}
  function lum(h){var a=rgb(h).map(function(v){v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*a[0]+.7152*a[1]+.0722*a[2]}
  function con(a,b){var x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)}
  function mix(a,b,k){var x=rgb(a),y=rgb(b);return hex(x.map(function(v,i){return v+(y[i]-v)*k}))}
  function fit(c,bg,to,min){for(var k=0;k<=1;k+=.04){var m=mix(c,to,k);if(con(m,bg)>=min)return m}return to}
  F.colors=function(c){
    var on=function(x){return con(x,"#ffffff")>=4.2||con(x,"#ffffff")>con(x,"#000000")?"#ffffff":"#000000"},L={},D={};
    L.fill=fit(c,"#ffffff","#000000",1.35);D.fill=fit(c,"#000000","#ffffff",2.2);       // still shows as a button on white, and on black
    L.text=fit(c,"#ffffff","#000000",4.6);D.text=fit(c,"#000000","#ffffff",7);          // readable as words on white, and on black
    [L,D].forEach(function(x){x.on=on(x.fill);x.deep=mix(x.fill,x.on==="#ffffff"?"#000000":"#ffffff",.18)});
    return {light:L,dark:D};
  };
  function css(c){
    var k=F.colors(c),v=function(x){return "--blue:"+x.fill+";--blue-deep:"+x.deep+";--blue-line:"+x.deep+";--fon:"+x.on+";--acc:"+x.text+";"};
    return ":root,:root[data-theme=light]{"+v(k.light)+"}@media (prefers-color-scheme:dark){:root:not([data-theme=light]){"+v(k.dark)+"}}:root[data-theme=dark]{"+v(k.dark)+"}"+
      ".top{color:var(--fon)}.btn:not(.line){color:var(--fon)}.top :focus-visible{outline-color:var(--fon)}.top .btn,.top .btn:hover{background:var(--fon);color:var(--blue)}"+
      "@media print{:root,:root[data-theme]{"+v(k.light)+"}}";
  }

  // ---------- the firm's file ----------
  F.clean=function(j,soft){
    if(!j||typeof j!=="object")return null;
    function s(x,n){return String(x==null?"":x).replace(/[\u0000-\u001f]+/g," ").trim().slice(0,n)}
    function pic(x,n){x=String(x||"");return /^data:image\/(png|jpeg|webp);base64,[A-Za-z0-9+\/=]+$/.test(x)&&x.length<n?x:""}
    var o={name:s(j.name,48),wa:s(j.wa,20).replace(/\D/g,""),color:/^#[0-9a-f]{6}$/i.test(j.color)?j.color.toLowerCase():"#2b10ff",logo:pic(j.logo,4e5),icon:pic(j.icon,2e5),named:!!j.named,bare:!!j.bare,reg:s(j.reg,140).replace(/[.\s]+$/,""),site:/^https:\/\/[^\s"'<>]+$/.test(j.site||"")?String(j.site).slice(0,200):""};
    return o.name&&(soft||(o.wa.length>9&&o.wa.length<16))?o:null;
  };
  // the name as it stands in the header: logo on a white tile, so any logo shows on any colour,
  // except a white logo (bare), which stands straight on the colour
  F.badge=function(f){
    var w=el("span",f.logo&&f.bare?"fb bare":"fb");
    if(f.logo){var i=el("img");i.src=f.logo;i.alt=f.named?f.name:"";w.append(i)}
    else w.append(el("i",null,f.name.split(/[^A-Za-z0-9]+/).filter(Boolean).map(function(x){return x.charAt(0).toUpperCase()}).join("").slice(0,2)||"•"));
    if(!(f.logo&&f.named))w.append(el("b",null,f.name));
    return w;
  };
  F.link=function(page,rest){var h=[F.id?"f="+F.id:"",rest||""].filter(Boolean).join("&");return page+(h?"#"+h:"")};

  function paint(){
    var f=F.d;if(!f)return;
    var st=document.getElementById("fmc")||el("style");st.id="fmc";st.textContent=css(f.color);document.head.append(st);
    var m=document.querySelector("meta[name=theme-color]");if(m)m.content=F.colors(f.color).light.fill;
    if(!document.body)return;
    var a=document.querySelector(".top .logo"),book=/client-book/.test(location.pathname);
    if(a){a.textContent="";a.append(F.badge(f));a.classList.add("firm");a.setAttribute("aria-label",f.name);
      if(book)a.href=F.link("client-book.html");else if(f.site)a.href=f.site;else a.removeAttribute("href")}
    [["link[rel=icon]"],["link[rel=apple-touch-icon]"]].forEach(function(q){var l=document.querySelector(q[0]);if(l&&(f.icon||f.logo)){l.type="image/png";l.href=f.icon||f.logo}});
    var t=document.querySelector("meta[name=apple-mobile-web-app-title]");if(t)t.content=f.name;
    var nav=document.getElementById("nav");if(nav)nav.querySelectorAll("a").forEach(function(x){var h=x.getAttribute("href").split("#")[0];if(h==="client-book.html"||h==="onboard.html")x.href=F.link(h)});
    var law=document.querySelector(".foot .law");
    if(law&&!law.dataset.f){law.dataset.f="1";var last=law.lastElementChild,links=last.innerHTML.replace(/^[^<]*/,"Read PulsEdge's ").replace(">Privacy<",">privacy note<");
      law.textContent="";law.append(el("p",null,f.name+(f.reg?". "+f.reg:"")+"."),el("p",null,"The news, prices and explanations come from PulsEdge and are for information only. PulsEdge is not registered with SEBI as an investment adviser or research analyst. Nothing on this page says what to buy, sell or hold."));
      last=el("p");last.innerHTML=links;law.append(last)}
    var main=document.getElementById("main");
    if(main&&!main.querySelector(".fp")){var p=el("div","fp");p.append(F.badge(f));main.prepend(p)}
  }
  function drawn(fn){if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",fn);else fn()}
  function show(){doc.classList.remove("fw")}
  // the firm's file isn't there: say so, and don't put another name on the page
  function off(text){
    drawn(function(){var m=document.getElementById("main");if(m){m.textContent="";m.append(el("h1",null,"This page isn't switched on."),el("p","lead",text))}
      var t=document.querySelector(".top");if(t)t.style.visibility="hidden";show()});
  }

  var q=/[#&]f=([a-z0-9][a-z0-9-]{1,39})(?=&|$)/.exec(location.hash),me;
  if(q)F.id=q[1];
  else if(here&&here.hasAttribute("data-me")&&!location.hash&&(me=get("pe_me"))&&/^[a-z0-9][a-z0-9-]{1,39}$/.test(me.fm||""))F.id=me.fm;
  F.trial=F.id==="preview"||F.id==="sample";

  if(!F.id){F.ready=Promise.resolve(null);return F}
  F.d=F.clean(get(F.id==="preview"?"pe_firm":"pe_firm_"+F.id),F.id==="preview");
  if(F.d)paint();else doc.classList.add("fw");
  F.ready=(F.id==="preview"?Promise.resolve(F.d):fetch("firms/"+F.id+".json",{cache:"no-store"}).then(function(r){
    if(r.status===404)return null;if(!r.ok)throw new Error(r.status);return r.json().then(F.clean)
  }).catch(function(e){if(F.d)return F.d;throw e})).then(function(f){
    F.d=f;
    if(!f){try{localStorage.removeItem("pe_firm_"+F.id)}catch(e){}
      off(F.id==="preview"?"This preview only opens on the device it was made on.":"Ask your adviser for a new link.");return new Promise(function(){})}
    if(F.id!=="preview")put("pe_firm_"+F.id,f);
    return new Promise(function(ok){drawn(function(){paint();show();ok(f)})});
  },function(e){console.error(e);off("The page didn't load. Check your connection and open it again.");return new Promise(function(){})});
  return F;
})();
