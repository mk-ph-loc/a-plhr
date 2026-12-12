AL = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ"
def enc(s, k): return "".join(AL[(AL.index(c) + k) % 24] if c in AL else c for c in s)
def dec(s, k): return enc(s, -k)
def rle(s):
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]: j += 1
        out.append(f"{j-i}{s[i]}"); i = j
    return "".join(out)
