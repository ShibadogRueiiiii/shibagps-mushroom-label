const fs=require('fs');
const html=fs.readFileSync(__dirname+'/index.html','utf8');
const core=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
const m={exports:{}}; new Function('module','exports',core)(m,m.exports);
const {CATEGORIES,PHOTOS,tally,summarize,confirmedList,CONSENSUS}=m.exports;
let fail=0; const ok=(c,n)=>{console.log((c?'PASS':'FAIL')+' '+n); if(!c)fail++;};
ok(CATEGORIES.length===6,'六分類');
ok(CATEGORIES.reduce((a,c)=>a+c.items.length,0)===36,'共36種');
ok(CONSENSUS===10,'共識門檻10');
ok(PHOTOS.length>=8,'首批照片清單');
// 去重：同裝置同照片投兩次只算一票
let v=[{photoId:'photo-001',species:'小紫蘑菇',deviceId:'a'},{photoId:'photo-001',species:'小紅蘑菇',deviceId:'a'}];
ok(summarize('photo-001',tally(v)['photo-001']).totalVotes===1,'同裝置去重');
// 9票未達標、10票達標
v=Array.from({length:9},(_,i)=>({photoId:'photo-001',species:'小紫蘑菇',deviceId:'d'+i}));
ok(!summarize('photo-001',tally(v)['photo-001']).confirmed,'9票未確認');
v.push({photoId:'photo-001',species:'小紫蘑菇',deviceId:'d9'});
ok(summarize('photo-001',tally(v)['photo-001']).confirmed,'10票已確認');
// 分散投票不達標
v=[...Array.from({length:6},(_,i)=>({photoId:'photo-002',species:'小紅蘑菇',deviceId:'a'+i})),
   ...Array.from({length:6},(_,i)=>({photoId:'photo-002',species:'小黃蘑菇',deviceId:'b'+i}))];
ok(!summarize('photo-002',tally(v)['photo-002']).confirmed,'分散6+6未確認');
// 匯出已確認清單
v=Array.from({length:10},(_,i)=>({photoId:'photo-003',species:'小冰藍蘑菇',deviceId:'x'+i}));
const list=confirmedList(v);
ok(list.length===1&&list[0].species==='小冰藍蘑菇'&&list[0].votes===10,'匯出已確認JSON內容');
// 手機不溢出基本檢查：viewport + max-width + 圖片100%
ok(html.includes('width=device-width')&&html.includes('max-width:560px')&&html.includes('.photoWrap img{width:100%'),'手機版面設定');
console.log(fail?('FAILED '+fail):'ALL PASS'); process.exit(fail?1:0);
