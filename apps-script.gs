// ShiBaGPS 蘑菇標注網站後端（Google Apps Script + Google Sheet）
// 資料表：試算表分頁「votes」，欄位：photoId | species | deviceId | time
// 共識門檻 10 票同種類 = 已確認（由前端計算，這裡只存投票並去重）
var SHEET_NAME = 'votes';

function sheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) {
    sh = ss.insertSheet(SHEET_NAME);
    sh.appendRow(['photoId', 'species', 'deviceId', 'time']);
  }
  return sh;
}

function readVotes_() {
  var rows = sheet_().getDataRange().getValues();
  var out = [];
  for (var i = 1; i < rows.length; i++) {
    if (!rows[i][0]) continue;
    out.push({ photoId: String(rows[i][0]), species: String(rows[i][1]),
               deviceId: String(rows[i][2]), time: String(rows[i][3]) });
  }
  return out;
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

// GET：回傳全部投票，前端計算票數與共識
function doGet() {
  return json_({ ok: true, votes: readVotes_() });
}

// POST：記錄一票，同裝置同照片去重
function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var v = JSON.parse(e.postData.contents);
    if (!v.photoId || !v.species || !v.deviceId) {
      return json_({ ok: false, error: '資料不完整' });
    }
    var votes = readVotes_();
    for (var i = 0; i < votes.length; i++) {
      if (votes[i].photoId === v.photoId && votes[i].deviceId === v.deviceId) {
        return json_({ ok: false, error: '這張你已經投過了' });
      }
    }
    sheet_().appendRow([v.photoId, v.species, v.deviceId, v.time || new Date().toISOString()]);
    return json_({ ok: true });
  } finally {
    lock.releaseLock();
  }
}
