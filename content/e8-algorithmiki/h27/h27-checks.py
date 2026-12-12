"""Έλεγχος Ώρας 27: οι απαντήσεις των μπιτονιών και του βαρκάρη επαληθεύονται με κώδικα."""
from collections import deque
def bfs(caps, start, goal, tap=True):
    s = tuple(start); seen = {s: 0}; q = deque([s])
    while q:
        c = q.popleft()
        if goal(c): return seen[c]
        for i in range(len(caps)):
            nx = []
            if tap and c[i] < caps[i]: t = list(c); t[i] = caps[i]; nx.append(tuple(t))
            if c[i]: t = list(c); t[i] = 0; nx.append(tuple(t))
            for j in range(len(caps)):
                if i != j and c[i] and c[j] < caps[j]:
                    m = min(c[i], caps[j] - c[j]); t = list(c); t[i] -= m; t[j] += m; nx.append(tuple(t))
            for t in nx:
                if t not in seen: seen[t] = seen[c] + 1; q.append(t)
    return None
def _all():
    e = []
    if bfs((5, 3), (0, 0), lambda c: 1 in c) != 4: e.append("5,3 → 1: 4 εντολές")
    if bfs((5, 7), (0, 0), lambda c: 6 in c) != 10: e.append("5,7 → 6: 10 εντολές (ΦΤ, για τους γρήγορους)")
    if bfs((6, 2), (0, 0), lambda c: 5 in c) is not None: e.append("6,2 → 5 δεν πρέπει να βγαίνει")
    # εντολές των ΦΤ/ΦΑ/ΦΣ
    def mv(a, b, x, y, ca, cb): m = min(x, cb - y); return x - m, y + m
    if mv(5, 3, 5, 0, 5, 3) != (2, 3): e.append("Μετακίνησε(5,3) από 5,0")
    if mv(3, 5, 3, 1, 3, 5) != (0, 4): e.append("Μετακίνησε(3,5) από 3,1")
    if mv(4, 3, 4, 0, 4, 3) != (1, 3): e.append("Μετακίνησε(4,3) από 4,0")
    return e
def check_bank(q, h):
    if q["id"] == f"{h.prefix}-E8-H27-Q01":
        for m in _all(): h.err(m)
