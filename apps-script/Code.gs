/**
 * AI 사용설명서 ↔ 구글 시트 연결 (Apps Script 웹앱)
 *
 * 쓰는 법 (카드 'GitHub 6 · 구글 시트를 DB로'):
 *  1. 구글 시트 메뉴 [확장 프로그램 → Apps Script] → 이 코드를 붙여넣고 저장
 *  2. 함수 setup 을 한 번 실행(권한 승인) → '피드백', '추가자료' 탭이 생김
 *  3. [배포 → 새 배포 → 웹 앱] 실행 사용자: 나, 액세스: 모든 사용자 → 배포
 *  4. 나온 …/exec 주소를 assets/config.js 의 SHEET_API 에 넣고 GitHub에 올림
 *  코드를 고치면 [배포 관리 → 새 버전]으로 다시 배포해야 반영됩니다.
 *
 * 이 주소는 누구나 부를 수 있는 '공개 입구'라서, 아래에서 받을 수 있는 내용을 좁게 검사합니다.
 * 개인정보(이름·연락처)는 받지 않습니다.
 */
const TAB_FEEDBACK = '피드백';
const TAB_RESOURCES = '추가자료';
const RES_HEAD = ['name', 'kind', 'area', 'url', 'desc', 'stars'];
const AREAS = ['basic', 'office', 'hangul', 'design', 'work', 'video', 'github', 'harness', 'guide', 'etc'];

// 시트 메뉴 [확장 프로그램 → Apps Script]로 만들었으면 비워 둡니다.
// script.google.com에서 따로 만들었으면, 시트 주소 /d/ 와 /edit 사이의 글자를 붙여넣습니다.
// (이 값은 GitHub에 올리지 않고 Apps Script 편집기에만 적습니다.)
const SHEET_ID = '';
function book_() {
  return SHEET_ID ? SpreadsheetApp.openById(SHEET_ID) : SpreadsheetApp.getActive();
}

function setup() {
  const ss = book_();
  let fb = ss.getSheetByName(TAB_FEEDBACK) || ss.insertSheet(TAB_FEEDBACK);
  if (fb.getLastRow() === 0) fb.appendRow(['시간', '카드', '종류', '메모']);
  let rs = ss.getSheetByName(TAB_RESOURCES) || ss.insertSheet(TAB_RESOURCES);
  if (rs.getLastRow() === 0) {
    rs.appendRow(RES_HEAD);
    rs.appendRow(['예시: Claude Code 한국어 문서', '공식 문서', 'guide', 'https://code.claude.com/docs/ko/overview', '이 줄은 지우거나 고쳐도 돼요', '']);
  }
}

// 읽기: ?view=resources → 추가자료 탭을 JSON 배열로
function doGet(e) {
  const view = (e && e.parameter && e.parameter.view) || '';
  let out = [];
  if (view === 'resources') {
    const sh = book_().getSheetByName(TAB_RESOURCES);
    if (sh && sh.getLastRow() > 1) {
      const rows = sh.getRange(2, 1, sh.getLastRow() - 1, RES_HEAD.length).getValues();
      out = rows
        .filter(function (r) { return r[0] && /^https:\/\//.test(String(r[3])); })
        .map(function (r) {
          const o = {};
          RES_HEAD.forEach(function (k, i) { o[k] = String(r[i]).slice(0, 300); });
          if (AREAS.indexOf(o.area) < 0) o.area = 'etc';
          return o;
        });
    }
  }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}

// 쓰기: 카드 피드백 한 줄
function doPost(e) {
  try {
    const d = JSON.parse(e.postData.contents);
    const card = String(d.card || '');
    const kind = String(d.kind || '');
    if (!/^[a-z0-9-]{2,40}$/.test(card)) throw new Error('card');
    if (['good', 'stuck'].indexOf(kind) < 0) throw new Error('kind');
    const note = String(d.note || '').replace(/[\r\n]+/g, ' ').slice(0, 200);
    const lock = LockService.getScriptLock();
    lock.waitLock(5000);
    book_().getSheetByName(TAB_FEEDBACK).appendRow([new Date(), card, kind === 'good' ? '따라 했어요' : '막혔어요', note]);
    lock.releaseLock();
    return ContentService.createTextOutput('ok');
  } catch (err) {
    return ContentService.createTextOutput('rejected');
  }
}
