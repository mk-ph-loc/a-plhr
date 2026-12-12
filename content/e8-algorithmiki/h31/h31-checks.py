"""Έλεγχος Ώρας 31: τα παραδείγματα λαθών και οι αριθμοί επαληθεύονται με πραγματική εκτέλεση Python."""
def _all():
    e = []
    try: compile('print "Γεια"', "<x>", "exec"); e.append("print χωρίς παρενθέσεις έπρεπε να δίνει SyntaxError")
    except SyntaxError: pass
    try: eval("d")
    except NameError: pass
    else: e.append("η d έπρεπε να μην έχει οριστεί")
    if (3 + 5 + 7) / 2 != 7.5 or (3 + 5 + 7) / 3 != 5: e.append("μέσος όρος 3,5,7")
    if (2 + 4) / 3 == 3 or (2 + 4) / 2 != 3: e.append("μέσος όρος 2,4")
    if 2 + 3 != 5: e.append("2 + 3")
    # 9 κέρματα, 2 ζυγίσεις: δοκιμή όλων των θέσεων
    def weigh(w, a, b): sa, sb = sum(w[i] for i in a), sum(w[i] for i in b); return (sa > sb) - (sa < sb)
    for f in range(9):
        w = [2] * 9; w[f] = 1
        g = [(0, 1, 2), (3, 4, 5), (6, 7, 8)]
        r = weigh(w, g[0], g[1]); grp = g[2] if r == 0 else (g[1] if r > 0 else g[0])
        r2 = weigh(w, (grp[0],), (grp[1],)); found = grp[2] if r2 == 0 else (grp[1] if r2 > 0 else grp[0])
        if found != f: e.append(f"κέρματα: λάθος για f={f}")
    return e
def check_bank(q, h):
    if q["id"] == f"{h.prefix}-E8-H31-Q01":
        for m in _all(): h.err(m)
