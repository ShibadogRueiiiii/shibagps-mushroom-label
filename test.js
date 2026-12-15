const fs=require('fs');
const html=fs.readFileSync(__dirname+'/index.html','utf8');
const core=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
const m={exports:{}}; new Function('module','exports',core)(m,m.exports);
const {CATEGORIES,PHOTOS,tally,summarize,confirmedList,CONSENSUS,allSpecies,candidatesFor,DEFAULT_SCRIPT_URL,resolveScriptUrl,mergeVotes}=m.exports;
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
// v2 候選按鈕
ok(PHOTOS.every(p=>Array.isArray(p.candidates)&&p.candidates.length===4),'每張照片4個候選');
ok(PHOTOS.every(p=>p.candidates.every(s=>allSpecies().includes(s))),'候選皆為36種之一');
ok(candidatesFor(PHOTOS[0]).includes('小紫蘑菇'),'photo-001候選含正確種類小紫');
ok(candidatesFor({id:'photo-999'}).length===4,'無candidates自動產生4候選');
ok(JSON.stringify(candidatesFor({id:'photo-999'}))===JSON.stringify(candidatesFor({id:'photo-999'})),'自動候選穩定不亂跳');
ok(!html.includes('type="search"'),'移除搜尋框不用打字');
ok(html.includes('其他種類（全部 36 種）')&&html.includes('class="cand"'),'候選大按鈕+其他種類按鈕');
ok(html.includes('catName')&&html.includes('+c.name+'),'分類標題文字有填入');
ok(!html.includes('.cat.open.opts'),'修CSS選擇器bug');
// v4 預設雲端網址
ok(DEFAULT_SCRIPT_URL==='https://script.google.com/macros/s/AKfycbyPSFiHhsYXMl1IqK1o036H4-PyS3aCC5BswYiWueHh-WmXlfgfGxcwuPVUTebJcOHCwQ/exec','預設雲端網址寫死');
ok(resolveScriptUrl('')===DEFAULT_SCRIPT_URL&&resolveScriptUrl(null)===DEFAULT_SCRIPT_URL&&resolveScriptUrl('  ')===DEFAULT_SCRIPT_URL,'未填/清空用預設網址');
ok(resolveScriptUrl(' https://example.com/exec ')==='https://example.com/exec','自填網址覆寫預設');
ok(PHOTOS.length===119,'照片119張');
ok(PHOTOS.every(p=>p.src.endsWith('-v7.jpg')),'v7快取破除檔名');
ok(new Set(PHOTOS.map(p=>p.id)).size===119,'照片id不重複');
// 本機+雲端合併：雲端優先、同裝置同照片不重複計
const merged=mergeVotes(
 [{photoId:'photo-001',species:'小紫蘑菇',deviceId:'me'},{photoId:'photo-001',species:'小紫蘑菇',deviceId:'other'}],
 [{photoId:'photo-001',species:'小紅蘑菇',deviceId:'me'},{photoId:'photo-002',species:'小紅蘑菇',deviceId:'me'}]);
ok(merged.length===3,'合併去重3票');
ok(summarize('photo-001',tally(merged)['photo-001']).topSpecies==='小紫蘑菇','合併雲端優先');
ok(mergeVotes(null,[{photoId:'photo-001',species:'小紫蘑菇',deviceId:'me'}]).length===1,'雲端失敗退回本機票');
ok(html.includes('id="cloudStatus"')&&html.includes('已預設連線雲端投票'),'連線狀態顯示+預設說明');
// v5 紅圈座標逐張目視核對（裁切圖座標，圈中心=蘑菇叢集）
ok(PHOTOS.every(p=>p.x>0&&p.x<100&&p.y>0&&p.y<100&&p.d>=20&&p.d<=40),'紅圈座標與直徑合理');
ok(html.includes('$("ring").style.width=(p.d||22)+"%"'),'紅圈大小依照片設定');
const p11=PHOTOS.find(p=>p.id==='photo-011');
ok(p11.x===50.1&&p11.y===45.1,'photo-011紅圈已修到小冰藍蘑菇上');
ok(PHOTOS.every(p=>fs.existsSync(__dirname+'/'+p.src)),'119張照片檔案都存在');
console.log(fail?('FAILED '+fail):'ALL PASS'); process.exit(fail?1:0);
