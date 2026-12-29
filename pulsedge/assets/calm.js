// Some newsrooms publish headlines in capitals. calm("CO SIGNS SUPPLY DEAL WITH BHEL") gives "Co signs supply deal with BHEL".
// Tickers (the second argument, an object keyed by symbol) and common market abbreviations keep their capitals.
window.calm=(function(){
  var KEEP={};("NSE BSE SEBI RBI IPO FPO QIP OFS EBITDA PAT PBT EPS ARR USD INR EUR GBP US UK EU UAE USA GST FII DII FPI FDI ETF NCD NCLT NCLAT CEO CFO MD AGM EGM MOU LOI PLI EPC AI IT EV FY CR MW GW MT KG IIP CPI WPI GDP OPEC PSU NBFC ADR R&D M&A IRA PMC HAM BOT L1 JV LNG API USFDA FDA ANDA ISRO DRDO NHAI NTPC BHEL ONGC HAL LIC TCS SBI HDFC ICICI ITC L&T MRF NBCC RVNL IRFC BEL DLM LOA LOI PPA PPAS MCLR OCDS ITAT NPCL DCR AUM AESA MHCV LCV SMFG NIM NIMS SC HC CCI QOQ YOY BESS ESG ATM UPI SIP AMC GMV").split(" ").forEach(function(w){KEEP[w]=1});
  return function(h,syms){
    h=String(h||"");
    var l=h.replace(/[^A-Za-z]/g,""),up=l.replace(/[^A-Z]/g,"");
    if(l.length<16||up.length/l.length<.7)return h;
    var t=h.replace(/[A-Z][A-Z&']*[A-Z]|[A-Z]/g,function(w,i){
      var b=h.charAt(i-1),n=h.slice(i+w.length);
      if(w.length>3&&/S$/.test(w)&&KEEP[w.slice(0,-1)]&&!(syms&&syms[w]))return w.slice(0,-1)+"s";      // PPAS is PPAs
      if(/[0-9]/.test(b)||/^-?[0-9]/.test(n)||KEEP[w]||(syms&&syms[w]&&w.length>2))return w;
      return w.toLowerCase();
    });
    return t.replace(/(^|[:;.]\s+)([a-z])/g,function(_,a,b){return a+b.toUpperCase()});
  };
})();
