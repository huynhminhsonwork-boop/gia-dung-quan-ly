// Máy chủ đồng bộ (Google Apps Script). Dán vào script.google.com, đổi KEY, rồi
// Triển khai > Ứng dụng web > Thực thi bằng: Tôi, Quyền truy cập: Bất kỳ ai.
const KEY = 'DOI_MA_BAO_MAT_O_DAY';
const FILE = 'gia-dung-du-lieu.json';
function getFile_() { const it = DriveApp.getFilesByName(FILE); return it.hasNext() ? it.next() : null; }
function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function doGet(e) {
  if (((e && e.parameter && e.parameter.key) || '') !== KEY) return out_({ error: 'auth' });
  const f = getFile_();
  if (!f) return out_({ v: 0, data: null });
  const o = JSON.parse(f.getBlob().getDataAsString('UTF-8'));
  return out_({ v: o.v, data: o.data });
}
function doPost(e) {
  let b;
  try { b = JSON.parse(e.postData.contents); } catch (x) { return out_({ error: 'bad' }); }
  if (b.key !== KEY) return out_({ error: 'auth' });
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const f = getFile_();
    let cur = 0;
    if (f) cur = JSON.parse(f.getBlob().getDataAsString('UTF-8')).v || 0;
    if (cur && b.base !== cur) return out_({ conflict: true, v: cur });
    const v = Date.now();
    const body = JSON.stringify({ v: v, data: b.data });
    if (f) f.setContent(body); else DriveApp.createFile(FILE, body, MimeType.PLAIN_TEXT);
    return out_({ ok: true, v: v });
  } finally { lock.releaseLock(); }
}
