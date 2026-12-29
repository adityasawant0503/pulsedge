// Prints personal.html and advisers.html to pulsedge/assets. Run from this folder: node mk_personal.js
// The sample screens (p-*.jpg) are screenshots of my-page.html, client-book.html#sheet=sample1 and planner.html#sample.
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage();
for(const [f,o] of [['personal','PulsEdge-personal-plan'],['advisers','PulsEdge-for-advisers']]){
await p.goto('file://'+path.join(__dirname,f+'.html'),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
const over=await p.$$eval('.p',l=>l.map(e=>e.scrollHeight-e.clientHeight));if(over.slice(f==='personal'?1:0).some(x=>x>1))console.log(f,'runs over',over);
await p.pdf({path:path.join(__dirname,'../../pulsedge/assets',o+'.pdf'),preferCSSPageSize:true,printBackground:true})}
await b.close()})();
