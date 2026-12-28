// The header menu on phones, shared by every page except the homepage and the terminal (which have it in their own scripts).
(function(){
  var b=document.getElementById("menu"),n=document.getElementById("nav");if(!b||!n)return;
  function set(o){b.setAttribute("aria-expanded",String(o));b.setAttribute("aria-label",o?"Close menu":"Open menu");n.classList.toggle("open",o)}
  b.addEventListener("click",function(){set(b.getAttribute("aria-expanded")!=="true")});
  document.addEventListener("keydown",function(e){if(e.key==="Escape"&&n.classList.contains("open")){set(false);b.focus()}});
})();
