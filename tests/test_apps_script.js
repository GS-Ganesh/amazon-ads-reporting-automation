// Runs the Apps Script against a small fake of Google Sheets:  node tests/test_apps_script.js
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const tabs = {};
const tab = (rows) => ({
  rows,
  getDataRange() { return { getValues: () => this.rows }; },
  getLastRow() { return this.rows.length; },
  getRange(r, c, n, w) {
    return {
      getValues: () => this.rows.slice(r - 1, r - 1 + n).map((x) => x.slice(c - 1, c - 1 + w)),
      setValues: (v) => { assert(v.length === n && v.every((x) => x.length === w)); v.forEach((x, i) => { this.rows[r - 1 + i] = x; }); },
    };
  },
});
let released = 0;
const ctx = {
  Date,
  SpreadsheetApp: { getActiveSpreadsheet: () => ({
    getSheetByName: (n) => tabs[n] || null,
    insertSheet: (n) => (tabs[n] = tab([])),
    getSpreadsheetTimeZone: () => 'UTC' }) },
  LockService: { getDocumentLock: () => ({ waitLock() {}, releaseLock() { released += 1; } }) },
  Utilities: { formatDate: (d) => d.toISOString().slice(0, 10) },
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, '../apps-script/updateBrandReports.gs'), 'utf8'), ctx);

const head = ['period_type', 'period_start', 'source', 'item_id', 'sales', 'units', 'order_items', 'ad_spend', 'ad_sales'];
tabs['Automation Input'] = tab([head,
  ['WEEK', '2030-01-07', 'SALES', 'CHILD-1', 100, 4, 4, '', ''],
  ['WEEK', new Date('2030-01-07T00:00:00Z'), 'SALES', 'CHILD-1', 120, 5, 5, '', ''], // later pull replaces the first
  ['WEEK', '2030-01-07', 'SALES', 'CHILD-2', 80, 2, 2, '', ''],
  ['WEEK', '2030-01-07', 'ADS', 'Campaign', '', '', '', 50, 100],
  ['MONTH', '2030-01-01', 'SALES', 'CHILD-1', 900, 30, 28, '', '']]);
tabs['Weekly Report'] = tab([head, [new Date('2029-12-31T00:00:00Z'), 70, 3, 3, 10, 20, 2, 0.5, 0.14]]);

ctx.updateBrandReports();
const first = JSON.stringify(tabs['Weekly Report'].rows);
ctx.updateBrandReports();

const weekly = tabs['Weekly Report'].rows;
assert.strictEqual(JSON.stringify(weekly), first, 'running twice changes nothing');
assert.strictEqual(weekly.length, 3, 'older week kept, new week added once');
assert.strictEqual(weekly[1][0], '2029-12-31');
assert.strictEqual(JSON.stringify(weekly[2]), JSON.stringify(['2030-01-07', 200, 7, 7, 50, 100, 2, 0.5, 0.25]));
assert.strictEqual(tabs['Monthly Report'].rows[1][1], 900);
assert.strictEqual(tabs['Monthly Report'].rows[1][6], '', 'no ad spend means no ROAS');

tabs['Automation Input'].rows.push(['DAY', '2030-01-07', 'SALES', 'X', 1, 1, 1, '', '']);
assert.throws(() => ctx.updateBrandReports(), /Unknown period_type/);
assert.strictEqual(released, 3, 'the lock is always released');
console.log('Apps Script tests passed');
