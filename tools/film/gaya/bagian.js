// the nine parts of the film: length of each in seconds, AW4[n] = where part n starts
const BAG4=[0,8.2,5.5,4.5,4.5,10,3.5,2.5,3,7.2],AW4=BAG4.reduce((a,b,i)=>(a.push(i?a[i-1]+BAG4[i-1]:0),a),[]).map(v=>Math.round(v*1000)/1000),PJ4=AW4[9]+BAG4[9];
if(typeof module!=='undefined')module.exports={BAG4,AW4,PJ4};
