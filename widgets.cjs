const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
for(const aod of ['ONAL_AOD','ONLY_AOD']){
 const created=[];
 const hmUI={align:{LEFT:0},widget:{IMG:'image',IMG_DATE:'date',IMG_TIME:'time'},show_level:{ONLY_NORMAL:1,[aod]:2},createWidget:(type,o)=>created.push({type,...o})};
 vm.runInNewContext(fs.readFileSync('gtr-src/watchface/index.js','utf8'),{hmUI,WatchFace:def=>def.build()});
 assert.deepEqual(created.map(w=>[w.type,w.show_level]),[['image',1],['time',1],['date',1],['image',2],['time',2]]);
 for(const [idx,x,y,style] of [[1,98,198,'time'],[2,193,292,'calendar'],[4,148,212,'ambient_time']]){
   const w=created[idx],isDate=idx===2;
   for(const language of ['en','sc','tc']){
    const [p,q]=isDate?['month','day']:['hour','minute'];
    assert.equal(w[p+'_startX'],x);
    assert.equal(w[q+'_follow'],1);
    assert.equal(w[p+'_unit_'+language],'images/'+style+'/'+(isDate?'dash':'colon')+'.png');
    for(const key of [p,q]){
      assert.equal(w[key+'_startY'],y);assert.equal(w[key+'_zero'],1);
      const vals=w[key+(isDate?'_'+language:'')+'_array'];
      assert.equal(vals.length,10);
      vals.forEach((v,n)=>assert.equal(v,'images/'+style+'/'+n+'.png'));
    }
   }
 }
}
console.log("GTR 3 Pro: both AOD constants, all three locale arrays, positions, types and separator paths passed");
