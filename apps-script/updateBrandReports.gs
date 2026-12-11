/**
 * Fills the "Weekly Report" and "Monthly Report" tabs of one brand's Google Sheet.
 *
 * Make.com adds rows to the "Automation Input" tab with these columns:
 *   period_type | period_start | source | item_id | sales | units | order_items | ad_spend | ad_sales
 * period_type is WEEK or MONTH. source is SALES or ADS. item_id is a child ASIN or a campaign.
 *
 * Safe to run twice: a repeated item replaces the earlier one, and each period keeps a single report row.
 */
const INPUT_TAB = 'Automation Input';
const REPORT_TABS = { WEEK: 'Weekly Report', MONTH: 'Monthly Report' };
const REPORT_HEADERS = ['Period start', 'Sales', 'Units', 'Order items', 'Ad spend', 'Ad sales', 'ROAS', 'ACOS', 'TACOS'];

function updateBrandReports() {
  const lock = LockService.getDocumentLock();
  lock.waitLock(30000);
  try {
    const book = SpreadsheetApp.getActiveSpreadsheet();
    const input = book.getSheetByName(INPUT_TAB);
    if (!input) throw new Error('Missing tab: ' + INPUT_TAB);
    const zone = book.getSpreadsheetTimeZone();
    const toKey = (v) => (v instanceof Date ? Utilities.formatDate(v, zone, 'yyyy-MM-dd') : String(v).trim());
    const totals = summarize(input.getDataRange().getValues(), toKey);
    Object.keys(REPORT_TABS).forEach((type) => {
      const sheet = book.getSheetByName(REPORT_TABS[type]) || book.insertSheet(REPORT_TABS[type]);
      const current = sheet.getLastRow() > 1
        ? sheet.getRange(2, 1, sheet.getLastRow() - 1, REPORT_HEADERS.length).getValues() : [];
      const table = [REPORT_HEADERS].concat(mergeRows(current, totals[type] || {}, toKey));
      sheet.getRange(1, 1, table.length, REPORT_HEADERS.length).setValues(table);
    });
  } finally {
    lock.releaseLock();
  }
}

/** Input rows (with a header) to { WEEK: { start: totals }, MONTH: { start: totals } }. */
function summarize(values, toKey) {
  const header = values[0].map((h) => String(h).trim());
  const latest = {};
  values.slice(1).forEach((row) => {
    const r = {};
    header.forEach((h, i) => { r[h] = row[i]; });
    if (!r.period_start) return;
    const type = String(r.period_type).trim().toUpperCase();
    if (!REPORT_TABS[type]) throw new Error('Unknown period_type: ' + r.period_type);
    const start = toKey(r.period_start);
    latest[[type, start, r.source, r.item_id].join('|')] = { type: type, start: start, r: r };
  });
  const out = {};
  Object.keys(latest).forEach((k) => {
    const e = latest[k];
    out[e.type] = out[e.type] || {};
    const t = out[e.type][e.start] = out[e.type][e.start] || { sales: 0, units: 0, order_items: 0, ad_spend: 0, ad_sales: 0 };
    Object.keys(t).forEach((m) => { t[m] += Number(e.r[m]) || 0; });
  });
  return out;
}

/** Replace periods that have new totals, keep older periods, sort by date. */
function mergeRows(current, totals, toKey) {
  const byStart = {};
  current.forEach((row) => { if (row[0]) byStart[toKey(row[0])] = [toKey(row[0])].concat(row.slice(1)); });
  const ratio = (a, b) => (b ? a / b : '');
  Object.keys(totals).forEach((start) => {
    const t = totals[start];
    byStart[start] = [start, t.sales, t.units, t.order_items, t.ad_spend, t.ad_sales,
      ratio(t.ad_sales, t.ad_spend), ratio(t.ad_spend, t.ad_sales), ratio(t.ad_spend, t.sales)];
  });
  return Object.keys(byStart).sort().map((k) => byStart[k]);
}
