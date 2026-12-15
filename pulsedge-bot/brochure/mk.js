const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:794,height:1123}});await p.goto('file://'+process.env.D+'/brochure.html');await p.waitForTimeout(700);
await p.pdf({path:process.env.D+'/PulsEdge-Investor-Overview.pdf',format:'A4',printBackground:true,margin:{top:0,right:0,bottom:0,left:0}});
await p.screenshot({path:process.env.D+'/all.png',fullPage:true});await b.close()})();
