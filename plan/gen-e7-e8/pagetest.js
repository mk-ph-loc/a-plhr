// Δοκιμή σελίδων Ηλεκτρονικού Βιβλίου με Chromium (node playwright): κλικ σε καρτέλες και κουμπιά, έλεγχος σφαλμάτων κονσόλας.
// Χρήση: NODE_PATH=$(npm root -g) node plan/gen-e7-e8/pagetest.js interactives/vivlio/h22-*.html
const { chromium } = require("playwright"); const path = require("path");
(async () => {
  const br = await chromium.launch(); let bad = 0;
  for (const f of process.argv.slice(2)) {
    const pg = await br.newPage(), errs = [];
    pg.on("console", m => { if (m.type() === "error") errs.push(m.text()); }); pg.on("pageerror", e => errs.push("JS: " + e.message));
    pg.on("requestfailed", r => errs.push("δεν φορτώθηκε: " + r.url()));
    await pg.goto("file://" + path.resolve(f)); await pg.waitForTimeout(400);
    const tabs = await pg.$$('[role="tab"]'); let n = 0;
    const list = tabs.length ? tabs : [null];
    for (const t of list) {
      if (t) { await t.click().catch(() => {}); await pg.waitForTimeout(150); }
      const btns = await pg.$$(".bg-lab button:visible, .bg-lab [role=tabpanel]:not([hidden]) button");
      for (const b of btns.slice(0, 40)) { try { if (await b.isVisible() && !(await b.getAttribute("role"))) { await b.click({ timeout: 500 }); n++; } } catch (e) {} }
    }
    const txt = await pg.innerText("body");
    if (/η JavaScript δεν εκτελέστηκε|δεν μπόρεσε να ξεκινήσει|δεν υπάρχει engine|Άγνωστη μηχανή/i.test(txt)) errs.push("μήνυμα αποτυχίας στη σελίδα");
    console.log((errs.length ? "✘ " : "✔ ") + path.basename(f) + " (" + list.length + " καρτέλες, " + n + " κλικ)"); errs.slice(0, 6).forEach(e => console.log("   " + e)); if (errs.length) bad++;
    await pg.close();
  }
  await br.close(); process.exit(bad ? 1 : 0);
})();
