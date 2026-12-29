// The sums behind planner.html. Plain arithmetic on numbers someone types in: nothing here chooses, ranks or suggests.
// Growth and price rises are yearly rates applied smoothly through the year; loans use the bank's monthly rate (year / 12).
(function(root){
  "use strict";
  function m(r){return Math.pow(1+r/100,1/12)-1}
  var M={
    // money growing: start, plus an amount at the end of each month that rises by step% every year.
    // -> {end, paid, years:[value at the end of year 0,1,2...]}; fall = {pct, year}: a one-time drop at the end of that year
    grow:function(start,monthly,rate,years,step,fall){
      var v=start||0,paid=start||0,r=m(rate),out=[v],a=monthly||0;
      for(var y=1;y<=years;y++){
        for(var k=0;k<12;k++){v=v*(1+r)+a;paid+=a}
        if(fall&&fall.year===y)v*=1-fall.pct/100;
        out.push(v);a*=1+(step||0)/100;
      }
      return {end:v,paid:paid,years:out};
    },
    later:function(cost,rise,years){return cost*Math.pow(1+rise/100,years)},
    // the monthly amount that reaches a target; 0 when what is already saved gets there
    need:function(target,years,rate,saved,step){
      var gap=target-M.grow(saved,0,rate,years,0).end;if(gap<=0||years<=0)return Math.max(0,years<=0?gap:0);
      return gap/M.grow(0,1,rate,years,step).end;
    },
    // a loan paid down each month -> {months, interest, years:[balance at the end of year 0,1...]}; null when it never ends
    loan:function(bal,rate,pay){
      var r=rate/1200,b=bal,n=0,i=0,out=[b];if(!(bal>0))return {months:0,interest:0,years:[0]};
      if(pay<=b*r)return null;
      while(b>.005&&n<1200){var x=b*r;i+=x;b=Math.max(0,b+x-pay);n++;if(n%12===0)out.push(b)}
      if(n%12)out.push(0);return {months:n,interest:i,years:out};
    },
    // how many months money lasts when some of it goes out every month (no growth counted)
    lasts:function(money,out){return out<=0?Infinity:money/out},
    // the pot that pays a monthly amount, rising with prices, for some years: paid at the start of each month
    pot:function(monthly,rise,rate,years){
      var i=m(rise),g=m(rate),t=0,q=(1+i)/(1+g),f=1;for(var k=0;k<years*12;k++){t+=monthly*f;f*=q}return t;
    },
    // the same pot drawn down -> {years:[...], months it lasts (up to the limit)}
    draw:function(pot,monthly,rise,rate,years){
      var i=m(rise),g=m(rate),v=pot,a=monthly,out=[v],n=0,dry=null;
      for(var y=1;y<=years;y++){for(var k=0;k<12;k++){if(dry==null&&v<a-1e-6*a){dry=n}v=dry==null?(v-a)*(1+g):0;a*=1+i;n++}out.push(v)}
      return {years:out,months:dry==null?n:dry,dry:dry!=null};
    }
  };
  if(typeof module!=="undefined"&&module.exports)module.exports=M;else root.PlanMath=M;
})(this);
