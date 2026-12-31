#!/usr/bin/env python3
"""Kontrola návaznosti stromu (`data/osoby.py` + `data/zaznamy.json` projektu pluginu rodokmen).

Doplňuje šablonovou `tools/kontrola.py` o genealogickou logiku, kterou šablona nehlídá:
- Kekulého čísla: sudé číslo (≥ 2) je muž, liché (≥ 3) žena; rodič bez dítěte ve stromu (osiřelé číslo);
- roky: rodič mladší než 15 nebo starší než 60 (matka) / 75 (otec) při narození dítěte; rodič zemřelý před narozením dítěte
  (otec víc než rok před ním); dítě narozené před sňatkem rodičů (jen upozornění – legitimace); manželé s rozdílem věku přes 30 let;
  má-li rodič víc sňatků, platí ten, jehož fakt „×“ jmenuje druhého rodiče („× 1835 Lhota, Anna Malá“); nejmenuje-li ho žádný,
  bere se první rok sňatku jako dřív;
- příjmení syna a otce; přídomek za jménem („Jan Novák st.“, „Jan Novák mladší“) není příjmení;
- odkazy: klíče v `r` existují v zaznamy.json; `osoby` zápisů ukazují na existující čísla; zápis druhu N/O v `r` osoby, která
  v jeho `osoby` není (jen u zápisů s polem `osoby` – rozšíření skillu; zápisy bez něj jeden souhrnný řádek);
- texty: „doloženo“ v `f`/`note` u osoby se stavem `prob`/`ded`/`cizi`/`fam`/`spor`/`mh`/`unk`, pokud nejde o „doloženo listinou“
  ani o zápor („nedoloženo“, „není doloženo“).

Spouštění: `python3 <SKILL_DIR>/scripts/kontrola_stromu.py --data <projekt>/data` (bez -I; místo --data jde nastavit
proměnnou RODOKMEN_DATA). Návratový kód 1 při chybě (ne při upozornění), 2 když chybí složka dat nebo osoby.py či zaznamy.json
nejde přečíst (prázdný, jiné kódování, chyba zápisu) nebo osoby.py není čistý.
Roky se berou z pole `y` („* 1795“, „1810–1870“, i se spojovníkem „1810-1870“, „asi 1751–1813“) a z faktů `f` („* 14. 2. 1810“, „× 3. 5. 1835“, „† 1. 3. 1870“);
odhad („asi“, „~“) se bere s tolerancí ±3 roky. „† po 1850“ je jen dolní mez, ne rok úmrtí – kontrola ho nebere (od 18. 11. 2026;
dřív by z něj vyšlo „rodič zemřel před narozením dítěte“ u dítěte narozeného po roce 1850). Pohlaví z pole `sex` („M“/„F“), chybí-li, kontrola pohlaví se přeskočí.
"""
from __future__ import annotations

import re
import sys

from spolecne import ChybaDat, nacti_osoby, nacti_zaznamy, slozka_dat, stejne_jmeno

ROK = re.compile(r"(?<!\d)(1[5-9]\d\d|20[0-4]\d)(?!\d)")
NAR = re.compile(r"(?:^|[\s(;,])\*\s*(?:asi\s*|~\s*)?(?:\d{1,2}\.\s*\d{1,2}\.\s*)?(1[5-9]\d\d|20[0-4]\d)")
SNATEK = re.compile(r"(?:×|⚭)\s*(?:asi\s*|~\s*)?(?:\d{1,2}\.\s*\d{1,2}\.\s*)?(1[5-9]\d\d|20[0-4]\d)")
UMRTI = re.compile(r"†\s*(?:asi\s*|~\s*|před\s*)?(?:\d{1,2}\.\s*\d{1,2}\.\s*)?(1[5-9]\d\d|20[0-4]\d)")
KREST = re.compile(r"k[řr]est\s*(?:\d{1,2}\.\s*\d{1,2}\.\s*)?(1[5-9]\d\d)")
LETA_SE_SPOJOVNIKEM = re.compile(r"\d\s*-\s*(?:asi\s*|~\s*|před\s*)?\d")   # „1920-1940“ místo „1920–1940“
DOLOZENO = re.compile(r"(?<![a-zá-ž])doložen[oaý]", re.IGNORECASE)
NEDOLOZENE = ("prob", "ded", "cizi", "fam", "spor", "mh", "unk")   # mh, unk = stavy šablony pluginu
ZAPOR = re.compile(r"(nedoložen|není doložen|nejsou doložen|bez doložen|doloženo listinou|doložen listinou|doložena listinou|doloženo jen|doloženo pouze|ne doložen"
                   # název stavu jistoty údaje (sedm stavů od 12. 12. 2026), ne tvrzení, že osoba je doložena
                   r"|stav doložen|stavu doložen|stavem doložen|→ doložen|„doloženo“)", re.IGNORECASE)

PRIDOMKY = ("st.", "ml.", "nejst.", "nejml.", "starší", "mladší")   # stojí za příjmením, nejsou příjmení


class Osoba:
    def __init__(self, k: int, d: dict):
        self.k = k
        self.n = d.get("n", "")
        self.sex = d.get("sex")
        self.st = d.get("st")
        self.xst = (d.get("x") or {}).get("st")
        self.y = str(d.get("y") or "")
        self.f = list(d.get("f") or [])
        self.note = d.get("note") or ""
        self.r = list(d.get("r") or [])
        self.odhad = "asi" in self.y or "~" in self.y
        self.nar, self.umr = self._roky_z_y()
        text = "\n".join(self.f)
        if self.nar is None:
            m = NAR.search(text) or KREST.search(text)
            if m:
                self.nar = int(m.group(1))
                self.odhad = self.odhad or "asi" in text[max(0, m.start() - 6): m.end()] or "~" in text[max(0, m.start() - 6): m.end()]
        if self.umr is None:
            m = UMRTI.search(text)
            if m:
                self.umr = int(m.group(1))
        self.snatek = None
        m = SNATEK.search(text)
        if m:
            self.snatek = int(m.group(1))
        # každý sňatek zvlášť: (rok nebo None, znění faktu)
        self.snatky = [(int(s.group(1)) if (s := SNATEK.search(fakt)) else None, fakt)
                       for fakt in re.split(r"(?=[×⚭])", text) if fakt[:1] in ("×", "⚭")]

    def _roky_z_y(self):
        y = self.y
        if not y:
            return None, None
        if y.startswith("†"):
            r = ROK.search(y)
            return None, (int(r.group(1)) if r else None)
        roky = [int(x) for x in ROK.findall(y)]
        if len(roky) == 2 and y.startswith("*") and "†" not in y and 0 <= roky[1] - roky[0] < 15:
            return roky[0], None  # „* 1810–1812“ = nejisté narození, ne úmrtí
        if len(roky) == 2 and ("–" in y or LETA_SE_SPOJOVNIKEM.search(y)):
            return roky[0], roky[1]
        if roky:
            return roky[0], None
        return None, None

    def _casti_jmena(self) -> list[str]:
        return [c for c in self.n.replace("(?)", "").split() if c.lower() not in PRIDOMKY]

    def prijmeni(self) -> str:
        """Poslední slovo jména bez přídomku („Jan Novák st.“ → Novák)."""
        casti = self._casti_jmena()
        return casti[-1] if casti else ""

    def je_v(self, fakt: str) -> bool:
        """Jmenuje fakt tuhle osobu, tedy křestní jméno a do tří slov za ním příjmení? Samotné příjmení nestačí (Holý × Holice)."""
        casti, slova = self._casti_jmena(), re.findall(r"[^\W\d_]+", fakt)
        return len(casti) > 1 and any(stejne_jmeno(slovo, casti[0]) and any(stejne_jmeno(dalsi, casti[-1]) for dalsi in slova[i + 1:i + 4])
                                      for i, slovo in enumerate(slova))


def snatek_rodicu(otec: Osoba | None, matka: Osoba | None) -> int | None:
    """Rok společného sňatku rodičů. Jmenuje-li fakt „×“ jednoho z nich druhého, platí jen ten (bez roku = None) – sňatek
    s jiným partnerem není sňatek rodičů. Bez takového faktu první známý rok sňatku."""
    if otec and matka:
        spolecne = [rok for o, druhy in ((otec, matka), (matka, otec)) for rok, fakt in o.snatky if druhy.je_v(fakt)]
        if spolecne:
            return next((rok for rok in spolecne if rok is not None), None)
    return (otec.snatek if otec else None) or (matka.snatek if matka else None)


def main(argv: list[str]) -> int:
    try:
        data, _ = slozka_dat(argv)
        P = {k: Osoba(k, v) for k, v in nacti_osoby(data).items()}
        zaznamy = nacti_zaznamy(data)
    except ChybaDat as chyba:
        print(f"CHYBA: {chyba}", file=sys.stderr)
        return 2
    klice = {z["klic"]: z for z in zaznamy}
    chyby: list[str] = []
    upozorneni: list[str] = []

    def tol(o: Osoba) -> int:
        return 3 if o.odhad else 0

    for k, o in sorted(P.items()):
        # 1. pohlaví podle Kekulého čísla
        if k >= 2 and o.sex:
            cekane = "M" if k % 2 == 0 else "F"
            if o.sex != cekane:
                chyby.append(f"č. {k} {o.n}: pohlaví {o.sex}, Kekulého číslo čeká {cekane}")
        # 2. osiřelý rodič (dítě k//2 chybí)
        if k >= 2 and (k // 2) not in P:
            chyby.append(f"č. {k} {o.n}: dítě č. {k // 2} ve stromu není")
        # 3. roky vůči rodičům
        for rodic_k, role, minv, maxv in ((2 * k, "otec", 15, 75), (2 * k + 1, "matka", 15, 60)):
            r = P.get(rodic_k)
            if not r or o.nar is None:
                continue
            t = tol(o) + tol(r)
            if r.nar is not None:
                vek = o.nar - r.nar
                if vek < minv - t:
                    chyby.append(f"č. {k} {o.n} * {o.nar}: {role} č. {rodic_k} {r.n} * {r.nar} by měl(a) {vek} let")
                elif vek > maxv + t:
                    chyby.append(f"č. {k} {o.n} * {o.nar}: {role} č. {rodic_k} {r.n} * {r.nar} by měl(a) {vek} let")
            if r.umr is not None:
                mez = 1 if role == "otec" else 0
                if r.umr + mez < o.nar - t:
                    chyby.append(f"č. {k} {o.n} * {o.nar}: {role} č. {rodic_k} {r.n} † {r.umr} před narozením")
        # 4. sňatek rodičů vs. narození dítěte
        otec, matka = P.get(2 * k), P.get(2 * k + 1)
        sn = snatek_rodicu(otec, matka)
        if sn and o.nar is not None and o.nar < sn - tol(o):
            upozorneni.append(f"č. {k} {o.n} * {o.nar} před sňatkem rodičů {sn} (legitimace? druhé manželství?)")
        # 5. manželé – rozdíl věku
        if k % 2 == 0 and (k + 1) in P:
            m = P[k + 1]
            if o.nar is not None and m.nar is not None and abs(o.nar - m.nar) > 30 + tol(o) + tol(m):
                upozorneni.append(f"manželé č. {k} {o.n} * {o.nar} a č. {k + 1} {m.n} * {m.nar}: rozdíl {abs(o.nar - m.nar)} let")
        # 6. příjmení syna vs. otce (jen muži, jen upozornění)
        if k >= 4 and k % 2 == 0 and otec is not None and o.sex == "M":
            a, b = o.prijmeni().lower(), otec.prijmeni().lower()
            if a and b and a[:4] != b[:4]:
                upozorneni.append(f"č. {k} {o.n}: příjmení se liší od otce č. {2 * k} {otec.n}")
        # 7. odkazy r → zaznamy
        for klic in o.r:
            z = klice.get(klic)
            if z is None:
                chyby.append(f"č. {k} {o.n}: r obsahuje neexistující zápis {klic}")
            elif z.get("druh") in ("N", "O") and "osoby" in z and k not in (z.get("osoby") or []):
                upozorneni.append(f"č. {k} {o.n}: zápis {klic} (druh {z.get('druh')}) v r, ale osoba není v jeho `osoby`")
        # 8. „doloženo“ u nedoložených stavů
        if (o.xst or o.st) in NEDOLOZENE:
            for text in o.f + o.note.split("\n"):
                if DOLOZENO.search(text) and not ZAPOR.search(text):
                    vety = [v for v in re.split(r"[;.]\s", text) if DOLOZENO.search(v) and not ZAPOR.search(v)]
                    if vety:
                        upozorneni.append(f"č. {k} {o.n} (stav {o.xst or o.st}): „doloženo“ v textu: {vety[0][:110]}")
                        break

    # 9. zápisy → osoby; zápisy bez pole `osoby` (šablona ho nezná) jen souhrnem
    bez_osob = sum(1 for z in zaznamy if "osoby" not in z)
    if bez_osob:
        upozorneni.append(f"{bez_osob} zápisů bez pole osoby – rozšíření skillu, viz SKILL.md; kontrola osob v zápisech u nich neběží")
    for z in zaznamy:
        for n in z.get("osoby") or []:
            if int(n) not in P:
                chyby.append(f"zápis {z['klic']}: osoba č. {n} ve stromu není")

    print(f"Osob {len(P)}, zápisů {len(zaznamy)}." + ("" if P else " Ve slovníku P zatím nikdo není – nebylo co kontrolovat."))
    print(f"\nCHYBY ({len(chyby)}):")
    for c in chyby:
        print(" -", c)
    print(f"\nUPOZORNĚNÍ ({len(upozorneni)}):")
    for u in upozorneni:
        print(" -", u)
    return 1 if chyby else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
