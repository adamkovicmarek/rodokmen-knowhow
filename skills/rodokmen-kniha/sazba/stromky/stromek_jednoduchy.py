"""Stromek příbuzenství pro knihu rodu – střídmé podoby (jména na lince, tenký a okrasný rámeček,
vývod zleva doprava). Kreslí SVG; jednotky jsou milimetry (šířka sazby 170 mm), aby míry odpovídaly knize.
Data v OSOBY jsou vymyšlená rodina – nahraď je svými a uprav středy CX a řady Y."""
ROD = "#7a2e2e"
INK = "#26221c"
SEDY = "#6b6459"
PISMO = '"Iowan Old Style", Palatino, "Palatino Linotype", Georgia, serif'

# Vymyšlená rodina. klíč: (jméno, data dlouhá, data krátká, vztah k autorovi knihy, druh: primy | bok | nejiste | zde)
OSOBY = {
    "S": ("Josef Novák", "* 17. 3. 1843  † 2. 10. 1909", "1843–1909", "praděd", "primy"),
    "M": ("Anna Dvořáková", "* 6. 7. 1849  † 21. 1. 1924", "1849–1924", "prababička", "primy"),
    "J": ("František Svoboda", "* 28. 10. 1839  † 12. 6. 1897", "1839–1897", "praděd", "primy"),
    "B": ("Marie Svobodová", "† 9. 3. 1905", "† 1905", "prababička", "nejiste"),
    "V": ("Václav Novák", "* 15. 1. 1874  † 30. 11. 1941", "1874–1941", "děd", "primy"),
    "Mi": ("Kateřina Svobodová", "* 26. 7. 1879  † 27. 5. 1946", "1879–1946", "babička", "primy"),
    "Sl": ("Ludmila Nováková", "* 22. 4. 1903", "* 1903", "teta", "bok"),
    "P": ("Karel Novák", "* 5. 11. 1906", "* 1906", "otec", "zde"),
}
W, H = 36.0, 13.0
# středy osob ve svislém stromku
CX = {"S": 22, "M": 62, "J": 108, "B": 148, "V": 42, "Mi": 128, "Sl": 63, "P": 107}
Y = {"S": 2, "M": 2, "J": 2, "B": 2, "V": 34, "Mi": 34, "Sl": 66, "P": 66}


def t(x, y, s, size=3.1, fill=INK, anchor="middle", extra=""):
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'


def ln(x1, y1, x2, y2, w=0.25, dash="", color=ROD):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="{w}"{d}/>'


def kapitalky(jmeno):
    return f'<tspan style="font-variant:small-caps;letter-spacing:.03em">{jmeno}</tspan>'


# ---------- podoby osoby: vrací (svg, y boční spojnice) ----------
def osoba_linka(k, cx, y):
    """Jméno na lince, bez rámečku."""
    j, _, kr, _, druh = OSOBY[k]
    x0, x1 = cx - W / 2, cx + W / 2
    yl = y + 6.6
    s = []
    if druh == "zde":
        s.append(t(cx, y + 5, kapitalky(j), fill=ROD))
        s.append(ln(x0, yl, x1, yl, 0.5))
    elif druh == "nejiste":
        s.append(t(cx, y + 5, j, extra='font-style="italic"'))
        s.append(ln(x0, yl, x1, yl, 0.25, "1 0.8"))
    else:
        s.append(t(cx, y + 5, j))
        s.append(ln(x0, yl, x1, yl))
    s.append(t(cx, y + 10.2, kr, 2.65, SEDY))
    return "".join(s), 6.6


def osoba_ramecek(k, cx, y):
    """Tenký rámeček jednou linkou, uvnitř vztah, jméno, data."""
    j, dl, _, vz, druh = OSOBY[k]
    x0 = cx - W / 2
    sw = 0.5 if druh == "zde" else 0.25
    dash = ' stroke-dasharray="1 0.8"' if druh == "nejiste" else ""
    s = [f'<rect x="{x0:.2f}" y="{y:.2f}" width="{W}" height="{H}" fill="none" stroke="{ROD}" stroke-width="{sw}"{dash}/>']
    s.append(t(cx, y + 3.3, vz.upper(), 1.75, SEDY, extra='letter-spacing="0.12"'))
    s.append(t(cx, y + 7.6, j, 3.1, ROD if druh == "zde" else INK, extra='font-weight="600"' if druh == "zde" else ""))
    s.append(t(cx, y + 11.2, dl, 2.3, SEDY))
    return "".join(s), H / 2


def osoba_okrasny(k, cx, y):
    """Okrasný rámeček: vykrojené rohy a vnitřní vlasová linka."""
    j, dl, _, _, druh = OSOBY[k]
    x0, x1, y0, y1 = cx - W / 2, cx + W / 2, y, y + H
    r = 1.6

    def obrys(d, sw, dash=""):
        a, b, c, e = x0 + d, x1 - d, y0 + d, y1 - d
        p = (f"M{a + r:.2f},{c:.2f} L{b - r:.2f},{c:.2f} Q{b - r:.2f},{c + r:.2f} {b:.2f},{c + r:.2f} "
             f"L{b:.2f},{e - r:.2f} Q{b - r:.2f},{e - r:.2f} {b - r:.2f},{e:.2f} L{a + r:.2f},{e:.2f} "
             f"Q{a + r:.2f},{e - r:.2f} {a:.2f},{e - r:.2f} L{a:.2f},{c + r:.2f} Q{a + r:.2f},{c + r:.2f} {a + r:.2f},{c:.2f} Z")
        dd = f' stroke-dasharray="{dash}"' if dash else ""
        return f'<path d="{p}" fill="none" stroke="{ROD}" stroke-width="{sw}"{dd}/>'

    s = [obrys(0, 0.5 if druh == "zde" else 0.25, "1 0.8" if druh == "nejiste" else "")]
    s.append(obrys(0.8, 0.12))
    s.append(t(cx, y + 5.6, kapitalky(j), 2.75, ROD if druh == "zde" else INK))
    s.append(ln(cx - 6, y + 7.2, cx + 6, y + 7.2, 0.12))
    s.append(t(cx, y + 10.4, dl, 2.3, SEDY, extra='font-style="italic"'))
    return "".join(s), H / 2


def znak(druh, x, y):
    if druh == "kruhy":
        return (f'<rect x="{x - 2.4:.2f}" y="{y - 1.6:.2f}" width="4.8" height="3.2" fill="#fff"/>'
                f'<circle cx="{x - 0.8:.2f}" cy="{y:.2f}" r="1.25" fill="none" stroke="{ROD}" stroke-width="0.25"/>'
                f'<circle cx="{x + 0.8:.2f}" cy="{y:.2f}" r="1.25" fill="none" stroke="{ROD}" stroke-width="0.25"/>')
    if druh == "rovna":
        return (f'<rect x="{x - 2:.2f}" y="{y - 1.2:.2f}" width="4" height="2.4" fill="#fff"/>'
                + ln(x - 1.6, y - 0.55, x + 1.6, y - 0.55) + ln(x - 1.6, y + 0.55, x + 1.6, y + 0.55))
    if druh == "kosoctverec":
        return (f'<path d="M{x:.2f},{y - 1.3:.2f} L{x + 1.3:.2f},{y:.2f} L{x:.2f},{y + 1.3:.2f} L{x - 1.3:.2f},{y:.2f} Z" '
                f'fill="#fff" stroke="{ROD}" stroke-width="0.25"/>')
    return ""


def svisly(osoba, zn):
    """Stromek shora dolů: dva páry prarodičů, pár rodičů, děti."""
    s, mid = [], {}
    for k in OSOBY:
        g, m = osoba(k, CX[k], Y[k])
        mid[k] = Y[k] + m
        s.append(g)
    cary = []

    def par(a, b):
        ya = mid[a]
        xa, xb = CX[a] + W / 2, CX[b] - W / 2
        xm = (CX[a] + CX[b]) / 2
        cary.append(ln(xa, ya, xb, ya))
        return xm, ya

    def spoj(xm, ym, deti):
        ytop = Y[deti[0]]
        if len(deti) == 1 and abs(CX[deti[0]] - xm) < 0.1:
            cary.append(ln(xm, ym, xm, ytop))
            return
        yb = ytop - 6
        xs = [CX[d] for d in deti]
        cary.append(ln(xm, ym, xm, yb))
        cary.append(ln(min(xs), yb, max(xs), yb))
        for x in xs:
            cary.append(ln(x, yb, x, ytop))

    znaky = []
    for a, b, deti in (("S", "M", ["V"]), ("J", "B", ["Mi"]), ("V", "Mi", ["Sl", "P"])):
        xm, ym = par(a, b)
        spoj(xm, ym, deti)
        znaky.append(znak(zn, xm, ym))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 170 82" style="width:170mm" font-family=\'{PISMO}\'>' + "".join(cary) + "".join(znaky) + "".join(s) + "</svg>"


def vodorovny():
    """Vývod zleva doprava: osoba, rodiče, prarodiče (jen přímí předci, sourozenci se nevejdou)."""
    sl = {"P": (4, 37), "V": (62, 16), "Mi": (62, 58), "S": (120, 5), "M": (120, 27), "J": (120, 47), "B": (120, 69)}
    w = 46
    s, cary = [], []
    for k, (x, y) in sl.items():
        j, _, kr, vz, druh = OSOBY[k]
        if druh == "zde":
            s.append(t(x + 1, y - 1.4, kapitalky(j), 3.3, ROD, "start"))
            s.append(ln(x, y, x + w, y, 0.5))
        elif druh == "nejiste":
            s.append(t(x + 1, y - 1.4, j, 3.1, INK, "start", 'font-style="italic"'))
            s.append(ln(x, y, x + w, y, 0.25, "1 0.8"))
        else:
            s.append(t(x + 1, y - 1.4, j, 3.1, INK, "start"))
            s.append(ln(x, y, x + w, y))
        s.append(t(x + 1, y + 3.4, f"{kr} · {vz}", 2.3, SEDY, "start", 'font-style="italic"'))
    for d, o, m in (("P", "V", "Mi"), ("V", "S", "M"), ("Mi", "J", "B")):
        xd, yd = sl[d][0] + w, sl[d][1]
        xo, yo = sl[o]
        ym = sl[m][1]
        xm = (xd + xo) / 2
        cary += [ln(xd, yd, xm, yd), ln(xm, yo, xm, ym), ln(xm, yo, xo, yo), ln(xm, ym, xo, ym)]
        cary.append(znak("kruhy", xm, yd))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 170 76" style="width:170mm" font-family=\'{PISMO}\'>' + "".join(cary) + "".join(s) + "</svg>"


if __name__ == "__main__":
    import sys
    PODOBY = {"linka": lambda: svisly(osoba_linka, "kruhy"), "ramecek": lambda: svisly(osoba_ramecek, "rovna"),
              "okrasny": lambda: svisly(osoba_okrasny, "kosoctverec"), "vyvod": vodorovny}
    if len(sys.argv) != 2 or sys.argv[1] not in PODOBY:
        sys.exit("Použití: python3 stromek_jednoduchy.py <" + " | ".join(PODOBY) + "> > stromek.svg")
    print(PODOBY[sys.argv[1]]())
