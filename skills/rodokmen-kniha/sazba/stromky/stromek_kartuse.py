"""Stromek příbuzenství pro knihu rodu – okrasné ryté kartuše (barokní s mušlí, klasicistní s perlovcem,
rolverk, medailon s vavřínem). Kreslí SVG; jednotky jsou milimetry (šířka sazby 170 mm).
Data v OSOBY jsou vymyšlená rodina – nahraď je svými a uprav středy CX a řady RADA."""
import math

ROD, INK, SEDY = "#7a2e2e", "#26221c", "#6b6459"
PISMO = '"Iowan Old Style", Palatino, "Palatino Linotype", Georgia, serif'

# Vymyšlená rodina. klíč: (jméno, data, vztah k autorovi knihy, druh: "" | nejiste | zde)
OSOBY = {
    "S": ("Josef Novák", "* 17. 3. 1843  † 2. 10. 1909", "praděd", ""),
    "M": ("Anna Dvořáková", "* 6. 7. 1849  † 21. 1. 1924", "prababička", ""),
    "J": ("František Svoboda", "* 28. 10. 1839  † 12. 6. 1897", "praděd", ""),
    "B": ("Marie Svobodová", "† 9. 3. 1905", "prababička", "nejiste"),
    "V": ("Václav Novák", "* 15. 1. 1874  † 30. 11. 1941", "děd", ""),
    "Mi": ("Kateřina Svobodová", "* 26. 7. 1879  † 27. 5. 1946", "babička", ""),
    "Sl": ("Ludmila Nováková", "* 22. 4. 1903", "teta", ""),
    "P": ("Karel Novák", "* 5. 11. 1906", "otec", "zde"),
}
CX = {"S": 19.5, "M": 63.5, "J": 106.5, "B": 150.5, "V": 41.5, "Mi": 128.5, "Sl": 63, "P": 107}
RADA = {"S": 0, "M": 0, "J": 0, "B": 0, "V": 1, "Mi": 1, "Sl": 2, "P": 2}
HW = 18.0  # polovina šířky kartuše


def p(d, w=0.3, dash="", fill="none"):
    dd = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="{fill}" stroke="{ROD}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{dd}/>'


def ln(x1, y1, x2, y2, w=0.3):
    return p(f"M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}", w)


def zrcadlo(s):
    return s + f'<g transform="scale(-1,1)">{s}</g>'


def spirala(cx, cy, r, start, otacky=1.6, smer=1, w=0.25):
    """Voluta: spirála od vnějšího bodu (úhel start ve stupních) dovnitř."""
    body = []
    n = int(otacky * 28)
    for i in range(n + 1):
        t = i / n
        a = math.radians(start) + smer * t * otacky * 2 * math.pi
        rr = r * (1 - 0.78 * t)
        body.append(f"{cx + rr * math.cos(a):.2f},{cy + rr * math.sin(a):.2f}")
    return p("M" + " L".join(body), w)


def list_(x, y, uhel, delka=1.5, sirka=0.5, w=0.15):
    d = f"M0,0 Q{delka / 2:.2f},{-sirka:.2f} {delka:.2f},0 Q{delka / 2:.2f},{sirka:.2f} 0,0"
    return f'<g transform="translate({x:.2f},{y:.2f}) rotate({uhel:.1f})">{p(d, w)}</g>'


def text(k, H, posun=0.0):
    j, d, vz, druh = OSOBY[k]
    barva = ROD if druh == "zde" else INK
    return (f'<text x="0" y="{4.0 + posun:.2f}" font-size="1.75" fill="{SEDY}" text-anchor="middle" letter-spacing="0.14">{vz.upper()}</text>'
            f'<text x="0" y="{8.3 + posun:.2f}" font-size="2.65" fill="{barva}" text-anchor="middle" style="font-variant:small-caps;letter-spacing:.02em">{j}</text>'
            f'<text x="0" y="{12.0 + posun:.2f}" font-size="2.2" fill="{SEDY}" text-anchor="middle" font-style="italic">{d}</text>')


def sila(k):
    druh = OSOBY[k][3]
    return (0.55 if druh == "zde" else 0.3), ("1.1 0.8" if druh == "nejiste" else "")


# ---------- pět kartuší: vrací (svg v místních souřadnicích, výška, přesah nahoře, přesah dole) ----------
def k_barok(k):
    H, c = 15.0, 1.8
    w, dash = sila(k)

    def obrys(i, ww, dd=""):
        a, b, t, e = -HW + i, HW - i, i, H - i
        return p(f"M{a + c},{t} L{b - c},{t} A{c},{c} 0 0 0 {b},{t + c} L{b},{e - c} A{c},{c} 0 0 0 {b - c},{e} "
                 f"L{a + c},{e} A{c},{c} 0 0 0 {a},{e - c} L{a},{t + c} A{c},{c} 0 0 0 {a + c},{t} Z", ww, dd)

    s = obrys(0, w, dash) + obrys(0.85, 0.13)
    # mušle nahoře: vějíř žeber pod vroubkovaným obloukem, po stranách voluty
    zebra = ""
    konce = []
    for u in (-60, -30, 0, 30, 60):
        a = math.radians(u - 90)
        x, y = 2.5 * math.cos(a), -0.2 + 2.5 * math.sin(a)
        konce.append((x, y))
        zebra += ln(0, -0.2, x, y, 0.15)
    oblouk = f"M{konce[0][0]:.2f},{konce[0][1]:.2f} " + " ".join(f"A0.72,0.72 0 0 1 {x:.2f},{y:.2f}" for x, y in konce[1:])
    s += zebra + p(oblouk, 0.22)
    s += zrcadlo(p("M2.6,-0.9 C4.2,-1.4 5.6,-2.6 7.6,-2.2", 0.22) + spirala(7.6, -1.1, 1.1, -90, 1.5, 1, 0.22)
                 + p("M8.7,-1.1 C10,-0.4 11.5,-0.2 13,0", 0.18))
    # dole přívěsek s volutami
    s += p(f"M0,{H} c-1.1,1.1 -1.1,2.3 0,3.1 c1.1,-0.8 1.1,-2 0,-3.1", 0.22)
    s += zrcadlo(spirala(4.6, H + 1.0, 0.9, 90, 1.4, -1, 0.2) + p(f"M1,{H + 0.5} C2.4,{H + 1.2} 3.4,{H + 1.9} 4.6,{H + 1.9}", 0.2))
    return s + text(k, H), H, 2.9, 3.2


def k_klasicismus(k):
    H = 15.0
    w, dash = sila(k)
    s = p(f"M{-HW},0 H{HW} V{H} H{-HW} Z", w, dash)
    s += f'<rect x="{-HW + 0.95}" y="0.95" width="{2 * HW - 1.9}" height="{H - 1.9}" fill="none" stroke="{ROD}" stroke-width="0.42" stroke-linecap="round" stroke-dasharray="0.01 0.98"/>'
    # rozeta a vavřínové snítky nahoře
    s += f'<circle cx="0" cy="-1.5" r="0.95" fill="#fff" stroke="{ROD}" stroke-width="0.22"/><circle cx="0" cy="-1.5" r="0.3" fill="{ROD}"/>'
    snitka = p("M1.1,-1.5 Q4.5,-1.9 8.2,-0.7", 0.15)
    for i in range(5):
        x = 1.6 + i * 1.4
        y = -1.55 + 0.02 * i * i * 1.4
        snitka += list_(x, y - 0.1, -28) + list_(x, y + 0.1, 32)
    s += zrcadlo(snitka)
    # girlanda dole
    gir = p(f"M0,{H + 2.6} Q5,{H + 2.5} 9.5,{H}", 0.15)
    for i in range(6):
        t = i / 6
        x = 9.5 * t
        y = H + 2.6 - 2.6 * t * t
        gir += list_(x + 0.3, y - 0.15, -35 - 25 * t, 1.3) + list_(x + 0.3, y + 0.15, 40 - 25 * t, 1.3)
    s += zrcadlo(gir + f'<circle cx="9.5" cy="{H}" r="0.45" fill="{ROD}"/>')
    return s + text(k, H), H, 2.5, 3.2


def k_rolverk(k):
    H, r = 15.0, 1.45
    w, dash = sila(k)
    roh = spirala(-HW, 0, r, 90, 1.5, 1, 0.28)
    konec = r * (1 - 0.78 * (0.75 / 1.5))
    roh += p(f"M{-HW},{r} L{-HW},{H / 2}", w, dash) + p(f"M{-HW + konec:.2f},0 L0,0", w, dash)
    ctvrt = roh + p(f"M{-HW + 1.1},{2.4} L{-HW + 1.1},{H / 2} M{-HW + 2.6},1.1 L0,1.1", 0.13)
    pul = ctvrt + f'<g transform="translate(0,{H}) scale(1,-1)">{ctvrt}</g>'
    s = zrcadlo(pul)
    for y in (0, H):
        s += p(f"M0,{y - 1.1} L1.1,{y} L0,{y + 1.1} L-1.1,{y} Z", 0.22, fill="#fff")
    return s + text(k, H), H, 1.1, 1.1


def k_oval(k):
    H = 16.0
    ry = H / 2
    w, dash = sila(k)
    dd = f' stroke-dasharray="{dash}"' if dash else ""
    s = f'<ellipse cx="0" cy="{ry}" rx="{HW}" ry="{ry}" fill="none" stroke="{ROD}" stroke-width="{w}"{dd}/>'
    s += f'<ellipse cx="0" cy="{ry}" rx="{HW - 0.85}" ry="{ry - 0.85}" fill="none" stroke="{ROD}" stroke-width="0.13"/>'
    venec = ""
    for u in range(22, 84, 9):  # vavřín po spodním oblouku, od stuhy vzhůru
        a = math.radians(u)
        x, y = (HW + 1.0) * math.cos(a), ry + (ry + 1.0) * math.sin(a)
        tecna = math.degrees(math.atan2(-(ry + 1) * math.cos(a), (HW + 1) * math.sin(a)))
        venec += list_(x, y, tecna - 22, 1.7, 0.55) + list_(x, y, tecna + 22, 1.7, 0.55)
    s += zrcadlo(venec)
    # stuha dole
    s += zrcadlo(p(f"M0,{H + 1.0} C1.6,{H - 0.2} 3,{H + 0.4} 2.2,{H + 1.3} C1.6,{H + 1.9} 0.6,{H + 1.4} 0,{H + 1.0} "
                   f"M0.3,{H + 1.2} C1.2,{H + 2.2} 2.2,{H + 2.6} 3.4,{H + 3.2}", 0.2))
    s += f'<circle cx="0" cy="{H + 1.0}" r="0.4" fill="{ROD}"/>'
    s += f'<circle cx="0" cy="-1.1" r="0.5" fill="{ROD}"/>' + zrcadlo(list_(0.7, -1.1, -12, 1.6, 0.5))
    return s + text(k, H, 0.6), H, 1.6, 3.2


def prsteny(x, y):
    return (f'<rect x="{x - 2.5:.2f}" y="{y - 1.7:.2f}" width="5" height="3.4" fill="#fff"/>'
            f'<circle cx="{x - 0.85:.2f}" cy="{y:.2f}" r="1.3" fill="none" stroke="{ROD}" stroke-width="0.28"/>'
            f'<circle cx="{x + 0.85:.2f}" cy="{y:.2f}" r="1.3" fill="none" stroke="{ROD}" stroke-width="0.28"/>')


def kosoctverec(x, y, r=0.8):
    return f'<path d="M{x:.2f},{y - r:.2f} L{x + r:.2f},{y:.2f} L{x:.2f},{y + r:.2f} L{x - r:.2f},{y:.2f} Z" fill="{ROD}"/>'


def strom(kartus):
    _, H, nahore, dole = kartus("V")
    krok = H + nahore + dole + 13
    y0 = nahore + 1
    Y = {k: y0 + RADA[k] * krok for k in OSOBY}
    cary, znaky, lide = [], [], []
    for k in OSOBY:
        lide.append(f'<g transform="translate({CX[k]},{Y[k]:.2f})">{kartus(k)[0]}</g>')
    for a, b, deti in (("S", "M", ["V"]), ("J", "B", ["Mi"]), ("V", "Mi", ["Sl", "P"])):
        ym = Y[a] + H / 2
        xm = (CX[a] + CX[b]) / 2
        cary.append(ln(CX[a] + HW, ym, CX[b] - HW, ym))
        ytop = Y[deti[0]] - nahore
        if len(deti) == 1:
            cary.append(ln(xm, ym, xm, ytop))
            znaky.append(kosoctverec(xm, ytop - 0.2, 0.65))
        else:
            yb = ytop - 4.5
            xs = [CX[d] for d in deti]
            cary += [ln(xm, ym, xm, yb), ln(min(xs), yb, max(xs), yb)] + [ln(x, yb, x, ytop) for x in xs]
            znaky.append(kosoctverec(xm, yb))
            znaky += [kosoctverec(x, ytop - 0.2, 0.65) for x in xs]
        znaky.append(prsteny(xm, ym))
    vyska = Y["P"] + H + dole + 2
    hlavni = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 170 {vyska:.1f}" style="width:170mm" font-family=\'{PISMO}\'>' + "".join(cary) + "".join(znaky) + "".join(lide) + "</svg>"
    detail = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-23 {-nahore - 2:.1f} 46 {H + nahore + dole + 4:.1f}" style="width:105mm" font-family=\'{PISMO}\'>'
              + kartus("V")[0] + "</svg>")
    return hlavni, detail




if __name__ == "__main__":
    import sys
    PODOBY = {"barok": k_barok, "klasicismus": k_klasicismus, "rolverk": k_rolverk, "medailon": k_oval}
    if len(sys.argv) != 2 or sys.argv[1] not in PODOBY:
        sys.exit("Použití: python3 stromek_kartuse.py <" + " | ".join(PODOBY) + "> > stromek.svg")
    print(strom(PODOBY[sys.argv[1]])[0])
