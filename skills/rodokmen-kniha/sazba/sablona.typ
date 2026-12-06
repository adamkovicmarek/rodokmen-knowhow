// Šablona knihy rodu podle schválené ukázky podoby (znalosti kniha-sazba/ukazka-podoby, index.html a ukazka-podoby.pdf).
// Strana (A4, nebo fotokniha se spadávkou – viz FORMAT níž) je blok pevné výšky: sazba strany nikdy nepřeteče na další stranu, přetečení chytí mereni.py.
// Sazební obrazec 170 mm (vnitřní okraj 24 mm, vnější 16 mm, nahoře 17 mm, dole 16 mm); v něm hlavní sloupec 120 mm
// a postranní sloupec 42 mm vpravo (glosy, rámečky a stromek na okraji), nebo celá šíře 170 mm.
// Míry, písma a barvy jsou opsané ze stylu ukázky; svislé mezery mezi bloky píše md_na_typst.py výslovně (jako okraje CSS).
// Písmo: Iowan Old Style, iniciála Hoefler Text, značka sňatku Apple Symbols (macOS). `--input pismo=volne` (sestav.sh ho
// předá sám, když Mac písma chybí) sází volně šiřitelným Libertinus Serif, které má Typst vestavěné.
// `--input bez-obrazku=1` vysází totéž bez obrázků, ikon a podbarvení strany (pro měření linek, výplní a barev v mereni.py).
// Papír je bílý i na obrazovce: kniha se tiskne na bílý papír a náhled má ukazovat výsledek tisku.
// Kapitoly (soubory .typ) generuje md_na_typst.py z rukopisu; tenhle soubor importuje hlavní soubor knihy (ukazka.typ).

#let BEZ_OBRAZKU = sys.inputs.at("bez-obrazku", default: "0") == "1"
#let VOLNE_PISMO = sys.inputs.at("pismo", default: "mac") == "volne"
// Formát: `--input format=a4` (výchozí) = A4 bez spadávky; `--input format=fotokniha` = ořez 210 × 280 mm se spadávkou 3 mm
// na každé straně (fotokniha na výšku, např. CEWE „Velká A4“). Přesný rozměr ořezu a spadávky vždy odečti v programu tiskárny;
// mění se jen tady a v mereni.py (FORMATY). Okraje sazebního obrazce se měří od ořezu, spadávka se k nim přičte.
#let FORMATY = (a4: (w: 210mm, h: 297mm, spadavka: 0mm), fotokniha: (w: 210mm, h: 280mm, spadavka: 3mm))
#let FORMAT = sys.inputs.at("format", default: "a4")
#let _F = FORMATY.at(FORMAT, default: none)
#let _ = if _F == none { panic("Formát „" + FORMAT + "“ šablona nezná; povolené: " + FORMATY.keys().join(", ")) }
#let OREZ = (w: _F.w, h: _F.h)
#let SPADAVKA = _F.spadavka

#let PISMO = if VOLNE_PISMO { ("Libertinus Serif",) } else { ("Iowan Old Style", "Apple Symbols") }
#let PISMO_INICIALY = if VOLNE_PISMO { "Libertinus Serif" } else { "Hoefler Text" }

// --- barvy: jediné, které kniha smí mít (mereni.py je čte odsud) ------------------------------------------
#let INKOUST = rgb("#26221c")      // text
#let SEDA = rgb("#6b6459")         // záhlaví, čísla stran, podtitul, pramen citace
#let POPIS = rgb("#3f392f")        // okraj, popisky obrázků, poznámky, překlad citace
#let UDAJE = rgb("#4a443a")        // údaje v rodinném listu a cesta k autorovi
#let LINKA = rgb("#d9cfbd")        // linka pod záhlavím, pod nadpisem rámečku a v rodinném listu
#let BILA = rgb("#ffffff")         // číslo a lem špendlíku na mapě
#let PAPIR = BILA
// Barvy rodů: jména si uživatel přepíše tady (jedno místo); rukopis je volá hlavičkou `rod: <jméno>`.
#let BARVY_RODU = (
  "rod-1": rgb("#7a2e2e"),
  "rod-2": rgb("#2f5d46"),
  "rod-3": rgb("#2f4b6b"),
  "rod-4": rgb("#8a5a1e"),
  "rod-5": rgb("#5c5a34"),
  "rod-6": rgb("#5a3f6b"),
  "rod-7": rgb("#3f6b6b"),
  "rod-8": rgb("#9a4a2a"),
  "doba": rgb("#7a3b2e"),   // úvod části a stránky o době
  "neutral": rgb("#4a443a"),
)

#let barva_rodu(jmeno) = {
  if jmeno not in BARVY_RODU {
    panic("Rod „" + jmeno + "“ není v BARVY_RODU; povolená jména: " + BARVY_RODU.keys().join(", "))
  }
  BARVY_RODU.at(jmeno)
}

// --- řádek jako v prohlížeči --------------------------------------------------------------------------------
// Řádek = lh × velikost, písmo uprostřed (stoupání 1,036 em, klesání 0,329 em, zbytek řádkování napůl nahoru a dolů);
// mezery mezi odstavci a řádky jsou nulové, svislé mezery píše převod výslovně.
#let tx(s, lh, body) = {
  set text(size: s, top-edge: (1.036 + (lh - 1.365) / 2) * 1em, bottom-edge: -(0.329 + (lh - 1.365) / 2) * 1em)
  body
}
#let ti(s, lh, body, fill: INKOUST) = { set text(fill: fill); tx(s, lh, body) }
#let tb(s, lh, body, fill: INKOUST, zarovnani: left, styl: "normal", do_bloku: false, deleni: false) = block(width: 100%, {
  set align(zarovnani)
  set par(justify: do_bloku)
  set text(fill: fill, style: styl, hyphenate: deleni)
  tx(s, lh, body)
})

// --- řádkové obaly (první parametr je barva rodu) ---------------------------------------------------------
#let kurziva_(rod, x) = text(style: "italic", x)
#let ip_(rod, x) = text(style: "italic", fill: rod, x)
#let tucne_(rod, x) = text(weight: "bold", x)
#let sedy_(rod, x) = text(fill: SEDA, x)
#let rodb_(rod, x) = text(fill: rod, x)
#let kap_(rod, x) = smallcaps(text(tracking: 0.05em, x))
#let kap4_(rod, x) = smallcaps(text(tracking: 0.04em, fill: rod, x))
#let kap6_(rod, x) = smallcaps(text(tracking: 0.06em, fill: rod, x))
#let gb_(rod, x) = text(size: 9.4pt, kap4_(rod, x))
#let fb_(rod, x) = kap4_(rod, x)
#let sup_(rod, x) = text(size: 0.66em, baseline: -0.5em, fill: rod, style: "italic", x)
// číslo špendlíku v textu popisku
#let jcko(rod, c) = box(baseline: 1.9pt, width: 3.5mm, height: 3.5mm, radius: 50%, fill: rod,
  align(center + horizon, text(size: 7pt, fill: BILA, top-edge: "cap-height", bottom-edge: "baseline", c)))

// --- obrázky ------------------------------------------------------------------------------------------------
// V sazbě bez obrázků zůstane místo téže velikosti (hide), aby se nic neposunulo.
#let obr(cesta, ..args) = if BEZ_OBRAZKU { hide(image(cesta, ..args)) } else { image(cesta, ..args) }
// Ikona SVG kreslená barvou currentColor v barvě rodu.
#let ikona(cesta, rod, ..args) = {
  let svg = bytes(read(cesta).replace("currentColor", rod.to-hex()))
  if BEZ_OBRAZKU { hide(image(svg, format: "svg", ..args)) } else { image(svg, format: "svg", ..args) }
}
// Obrázek oříznutý na pevnou výšku (jako object-fit: cover); px, py = poloha výřezu 0–1.
// Poměr stran se měří až na obrázku otočeném podle příznaku EXIF (measure), jinak by výřez ukázal jinou část snímku.
#let vyrez(cesta, vyska, px, py) = layout(sz => {
  let m = measure(image(cesta))
  let pomer = m.width / m.height
  let w = sz.width
  let (iw, ih) = if w / vyska > pomer { (w, w / pomer) } else { (vyska * pomer, vyska) }
  box(width: w, height: vyska, clip: true, place(top + left, dx: (w - iw) * px, dy: (vyska - ih) * py,
    obr(cesta, width: iw, height: ih)))
})
// Mapa s očíslovanými špendlíky; znacky: (x: 0–1, y: 0–1, c: "1") nebo (vpravo:, nahore:, co:) pro znak v rohu.
#let mapa(cesta, rod, znacky) = layout(sz => {
  let m = measure(image(cesta))
  let pomer = m.width / m.height
  let w = sz.width
  let hh = w / pomer
  box(width: w, height: hh, {
    obr(cesta, width: w, height: hh)
    for z in znacky {
      if "c" in z {
        place(top + left, dx: z.x * w - 2.5mm, dy: z.y * hh - 2.5mm,
          circle(radius: 2.5mm, fill: rod, stroke: 0.4mm + BILA,
            align(center + horizon, text(size: 8pt, fill: BILA, top-edge: "cap-height", bottom-edge: "baseline", z.c))))
      } else {
        place(top + right, dx: -z.vpravo, dy: z.nahore, box(width: 13mm, z.co))
      }
    }
  })
})
// Obrázek s popiskem (popisek 8,3 b., heslo kapitálkami v barvě rodu).
#let figura(obrazek, popisek) = block(width: 100%, {
  obrazek
  if popisek != none {
    v(1.4mm)
    tb(8.3pt, 1.4, popisek, fill: POPIS)
  }
})

// --- strana ------------------------------------------------------------------------------------------------
// Blok pevné výšky; sudá strana má vnitřní okraj vpravo. Číslo strany 8 mm od spodního kraje.
#let strana(suda, cislo, telo) = page(
  width: OREZ.w + 2 * SPADAVKA, height: OREZ.h + 2 * SPADAVKA, fill: if BEZ_OBRAZKU { none } else { PAPIR },
  margin: (top: 17mm + SPADAVKA, bottom: 16mm + SPADAVKA, left: (if suda { 16mm } else { 24mm }) + SPADAVKA,
    right: (if suda { 24mm } else { 16mm }) + SPADAVKA),
  foreground: place(bottom + center, dy: -8mm - SPADAVKA, tx(9pt, 1.365, text(font: PISMO, fill: SEDA, cislo))),
  {
    set text(font: PISMO, lang: "cs", fill: INKOUST, hyphenate: false)
    set par(leading: 0pt, spacing: 0pt, justify: false)
    set block(spacing: 0pt)
    set grid(row-gutter: 0pt)
    block(width: 100%, height: 100%, breakable: false, tx(10.6pt, 1.365, telo))
  },
)

// Hlavní soubor knihy: `#show: kniha` (jazyk a písmo pro všechno mimo strany).
#let kniha(body) = {
  set document(title: "Kniha rodu")
  set text(font: PISMO, lang: "cs")
  body
}

#let zahlavi(rod, ikona, vlevo, vpravo) = block(width: 100%, stroke: (bottom: 0.3mm + LINKA), inset: (bottom: 1.6mm + 0.3mm), {
  set text(tracking: 0.14em, fill: SEDA)
  tx(8pt, 1.365, grid(columns: (1fr, auto), align: bottom,
    text(fill: rod, if ikona != none { box(baseline: 0.8mm, ikona) + h(1.6mm) } + upper(vlevo)),
    upper(vpravo)))
})

// Postranní sloupec vedle hlavního; okraj_nahore = odsazení okraje od horní hrany sloupců.
#let sloupce(hlavni, okraj, okraj_nahore: 0mm) = grid(columns: (120mm, 42mm), column-gutter: 8mm, align: top + left,
  hlavni, v(okraj_nahore) + okraj)

// --- nadpisy a odstavce -------------------------------------------------------------------------------------
#let nadpis_kapitoly(rod, x) = tb(21pt, 1.12, x, fill: rod)
#let podtitul(x) = tb(10.5pt, 1.5, x, fill: SEDA, styl: "italic", deleni: true)
#let oddil(rod, x) = tb(14pt, 1.365, x, fill: rod)

#let odstavec(body, odsad: false, vel: 10.6pt, fill: INKOUST) = block(width: 100%, {
  set text(hyphenate: true, fill: fill)
  // od Typstu 0.13 není text v bloku bez předělu odstavec a odsazení prvního řádku se neuplatní: odsazuje se mezerou
  tx(vel, 1.5, par(justify: true, if odsad { h(1.3em) } + body))
})

// Iniciála: písmeno přes tři řádky, text ho obtéká (první tři řádky užší), pak plná šířka.
// kusy = slova odstavce (první slovo bez prvního písmene).
#let iniciala(rod, pismeno, kusy, odsad: false) = context {
  let P = text(font: PISMO_INICIALY, size: 45pt, fill: rod, top-edge: "cap-height", bottom-edge: "baseline", pismeno)
  let ph = measure(P).height
  let sw = measure(P).width + 2.2mm
  let radek = 15.9pt
  let sloz(a, b) = {
    if odsad and a == 0 { h(1.3em) }
    kusy.slice(a, b).join([ ])
  }
  layout(sz => {
    let w = sz.width - sw
    let vys(k) = measure(block(width: w, odstavec(sloz(0, k)))).height
    let n = kusy.len()
    let k = n
    if vys(n) > 3 * radek + 0.5pt {
      let (od, do) = (1, n)
      k = 1
      while od <= do {
        let s = calc.quo(od + do, 2)
        if vys(s) <= 3 * radek + 0.5pt { k = s; od = s + 1 } else { do = s - 1 }
      }
    }
    block(width: 100%, {
      place(top + left, dy: 32.77pt - ph, P)
      pad(left: sw, odstavec(sloz(0, k) + if k < n { linebreak(justify: true) }))
      if k < n { odstavec(sloz(k, n)) }
    })
  })
}

// --- okraj ------------------------------------------------------------------------------------------------
#let linka_nad(rod, body) = block(width: 100%, stroke: (top: 0.25mm + rod), inset: (top: 1.4mm + 0.25mm), body)
// Glosa: heslo kapitálkami a text 8,3 b. pod linkou v barvě rodu; znaky = dva obrázky nad textem.
#let glosa(rod, body, znaky: none) = linka_nad(rod, {
  if znaky != none {
    grid(columns: (1fr, 1fr), column-gutter: 3mm, ..znaky.map(z => obr(z, width: 100%)))
    v(1.5mm)
  }
  tb(8.3pt, 1.42, body, fill: POPIS)
})
// Vzpomínka z nahrávky, odlišená od dokladů: citát kurzívou a kdo ji řekl.
#let vypravi(rod, citat, kdo) = linka_nad(rod, tb(9.4pt, 1.42, kap4_(rod, "Vypráví rodina"), fill: rod) + v(0.4mm)
  + tb(9.6pt, 1.35, [„] + citat + [“], styl: "italic", fill: POPIS) + v(0.8mm)
  + tb(7.6pt, 1.42, kdo, fill: SEDA))

// --- bloky hlavního textu -------------------------------------------------------------------------------------
#let citat(rod, orig, cs, pramen, kurziva: true) = pad(left: 7mm, right: 7mm,
  tb(10.6pt, 1.4, orig, styl: if kurziva { "italic" } else { "normal" }) + v(0.9mm)
  + tb(9.4pt, 1.42, cs, fill: POPIS) + v(1.1mm)
  + tb(8pt, 1.365, "— " + pramen, fill: SEDA))

#let ramecek_h(rod, x) = block(width: 100%, stroke: (bottom: 0.2mm + LINKA), inset: (top: 0.8mm, bottom: 0.9mm + 0.2mm),
  tb(9.4pt, 1.42, kap6_(rod, x), fill: rod)) + v(1.4mm)
// Rámeček: jediný druh, obrys 0,25 mm v barvě rodu; na okraji užší vnitřní okraj.
#let ramecek(rod, nadpis, obsah, na_okraji: false) = block(width: 100%, stroke: 0.25mm + rod,
  inset: if na_okraji { (x: 2.8mm, top: 2.8mm, bottom: 2.2mm) } else { (x: 4.6mm, top: 2.4mm, bottom: 2.6mm) }, {
  ramecek_h(rod, nadpis)
  obsah
})
// Řádek tabulky v rámečku: popisky v barvě rodu, u čtyř sloupců třetí odsazený 5 mm.
#let ramecek_tabulka(rod, sloupcu, bunky) = grid(columns: if sloupcu == 2 { (auto, 1fr) } else { (auto, 1fr, auto, 1fr) },
  align: top + left,
  ..bunky.enumerate().map(((i, b)) => {
    let s = calc.rem(i, sloupcu)
    let popisek = s == 0 or s == 2
    pad(top: 0.6mm, bottom: 0.6mm, left: if s == 2 { 5mm } else { 0mm }, right: if s == 0 { 3mm } else { 1mm },
      ti(8.8pt, 1.42, if popisek { box(b) } else { b }, fill: if popisek { rod } else { INKOUST }))
  }))
#let ramecek_text(x) = v(1.6mm) + tb(8.8pt, 1.42, x)

#let rodinny_list(rod, vpravo, muz, zena, dole) = {
  let clovek(jmeno, udaje) = block(tb(10.8pt, 1.4, jmeno) + tb(8.8pt, 1.4, udaje, fill: UDAJE))
  block(width: 100%, stroke: 0.25mm + rod, inset: (x: 4.6mm + 0.25mm, top: 2.2mm + 0.25mm, bottom: 1mm + 0.25mm), {
    block(width: 100%, stroke: (bottom: 0.2mm + LINKA), inset: (top: 1mm, bottom: 0.9mm + 0.2mm),
      grid(columns: (1fr, auto), align: bottom,
        ti(9.4pt, 1.4, kap6_(rod, "Rodinný list"), fill: rod),
        ti(8.6pt, 1.4, text(style: "italic", vpravo), fill: SEDA)))
    pad(top: 2mm, bottom: 1mm, grid(columns: (1fr, 9mm, 1fr), align: top,
      clovek(..muz), pad(top: 0.3mm, align(center, ti(12pt, 1.4, "⚭", fill: rod))), clovek(..zena)))
    v(1.2mm)
    block(width: 100%, stroke: (top: 0.2mm + LINKA), inset: (top: 1.4mm + 0.2mm, bottom: 1.6mm),
      tb(8.8pt, 1.4, dole, fill: UDAJE))
  })
}

// Cesta od předka k autorovi: kusy = (jméno, oddělovač, jméno, …); poslední jméno je autor.
#let cesta(rod, kusy) = tb(9pt, 1.45, {
  text(style: "italic", fill: rod, "Cesta k\u{a0}autorovi knihy:") + h(0.6mm)
  for (i, k) in kusy.enumerate() {
    if calc.odd(i) { h(0.6mm) + text(fill: SEDA, k) + h(0.6mm) + sym.zws }
    else if i == kusy.len() - 1 { box(kap4_(rod, k)) }
    else { box(k) }
  }
}, fill: UDAJE)

// Osa doby: položky (rok, text, rodina); události rodiny kurzívou.
#let osa(rod, polozky) = block(width: 100%, {
  for (rok, t, rodina) in polozky {
    grid(columns: (12mm, 1fr), tb(9.4pt, 1.4, rok, fill: rod), tb(9.4pt, 1.4, t, styl: if rodina { "italic" } else { "normal" }))
    v(1.3mm)
  }
})
#let osa_pozn(x) = tb(8.3pt, 1.5, x, fill: SEDA, do_bloku: true, deleni: true)

// Tabulka: horní linka 0,45 mm, spodní 0,25 mm v barvě rodu, záhlaví kapitálkami.
// sirky = šířky sloupců (poslední "auto" se nezalamuje), zahlavi a radky = obsah buněk.
#let tabulka(rod, sirky, zahlavi, radky) = block(width: 100%, stroke: (top: 0.45mm + rod, bottom: 0.25mm + rod),
  inset: (top: 0.45mm, bottom: 0.25mm),
  grid(columns: sirky, align: top + left,
    ..zahlavi.map(z => grid.cell(stroke: (bottom: 0.2mm + rod), pad(top: 0.9mm, bottom: 0.8mm, right: 1.6mm,
      ti(8.9pt, 1.35, kap6_(rod, z), fill: rod)))),
    ..radky.map(r => r.enumerate().map(((i, b)) => pad(top: 0.65mm, bottom: 0.65mm, right: 1.6mm,
      ti(8.9pt, 1.35, if i == r.len() - 1 { box(b) } else { b })))).flatten()))

// Strom rodu: řady osob (osoba(…) nebo snatek_ve_stromu(…)) spojené svislou linkou; natah = osoby přes celou šíři sloupce.
#let osoba(rod, jmeno, pozn, druh, natah) = context {
  let obsah = {
    set align(center)
    let j = ti(8.8pt, 1.365, jmeno, fill: if druh == "zde" { rod } else { INKOUST })
    if druh == "zde" { smallcaps(text(tracking: 0.04em, j)) } else if druh == "nej" { text(style: "italic", j) } else { j }
    if pozn != none { linebreak(); ti(7.5pt, 1.365, pozn, fill: SEDA) }
  }
  let cara = if druh == "zde" { 0.5mm + rod } else if druh == "nej" { (paint: rod, thickness: 0.25mm, dash: "dashed") } else { 0.25mm + rod }
  let w = if natah { 100% } else { calc.max(36mm, measure(obsah).width + 3mm) }
  box(width: w, stroke: (bottom: cara), inset: (x: 1.5mm, top: 0.6mm, bottom: 0.9mm + 0.25mm), obsah)
}
#let snatek_ve_stromu(rod, x) = grid.cell(align: horizon, ti(9.6pt, 1.365, x, fill: rod))
#let strom(rod, rady) = block(width: 100%, {
  for (i, r) in rady.enumerate() {
    if i > 0 { align(center, rect(width: 0.25mm, height: 3.6mm, fill: rod)) }
    align(center, grid(columns: r.len(), column-gutter: 5mm, align: bottom, ..r))
  }
})

// Legenda značek: (značka, text) ve dvou sloupcích.
#let legenda(polozky) = grid(columns: (1fr, 1fr), column-gutter: 8mm, row-gutter: 2mm, align: top,
  ..polozky.map(((z, t)) => pad(y: 1.1mm, grid(columns: (11mm, 1fr), align(center, z), tb(9.3pt, 1.4, t)))))
#let barvy(polozky) = grid(columns: 4 * (1fr,), column-gutter: 2mm, row-gutter: 1.6mm,
  ..polozky.map(((b, t)) => tb(9pt, 1.365, box(baseline: 0.4mm, rect(width: 3.2mm, height: 3.2mm, fill: b)) + h(1.8mm) + t)))

// Galerie znaků: 6 sloupců, obrázek 17 mm (prapor přes dva sloupce 13 mm), popisek 7,3 b.
#let znak_v_galerii(cesta, popisek, vyska: 17mm) = block(width: 100%,
  obr(cesta, width: 100%, height: vyska, fit: "contain") + v(1.2mm) + tb(7.3pt, 1.3, popisek, fill: POPIS, zarovnani: center))
#let galerie(polozky) = grid(columns: 6 * (1fr,), column-gutter: 4mm, row-gutter: 3mm, align: top, ..polozky)

// Nadpis kapitoly vedle znaku obce nebo útvaru.
#let nadpis_se_znakem(levy, cesta, popisek) = grid(columns: (1fr, 16mm), column-gutter: 4mm, align: top, levy,
  block(width: 100%, obr(cesta, width: 16mm, height: 13mm, fit: "contain") + v(0.8mm)
    + tb(7pt, 1.25, popisek, fill: POPIS, zarovnani: center)))

// --- strana části ---------------------------------------------------------------------------------------------
#let titul(rod, poradi, nazev, leta) = align(center,
  tb(9pt, 1.365, text(tracking: 0.34em, upper(poradi)), fill: SEDA, zarovnani: center) + v(1.5mm)
  + tb(32pt, 1.365, nazev, fill: rod, zarovnani: center) + v(0.5mm)
  + tb(15pt, 1.365, text(tracking: 0.12em, leta), zarovnani: center))
#let titulni_mapa(cesta, popisek) = figura(align(center, obr(cesta, width: 90%)), popisek)
#let znaky_casti(polozky) = align(center, grid(columns: polozky.len() * (30mm,), column-gutter: 8mm, align: top,
  ..polozky.map(((cesta, popisek)) => block(width: 100%, obr(cesta, width: 30mm, height: 18mm, fit: "contain") + v(1.2mm)
    + tb(7.6pt, 1.3, popisek, fill: POPIS, zarovnani: center)))))
#let fakta(rod, polozky) = grid(columns: (1fr, 1fr, 1fr), column-gutter: 5mm, align: top,
  ..polozky.map(((h, t)) => tb(9.8pt, 1.42, kap6_(rod, h), fill: rod) + v(0.6mm) + tb(8.8pt, 1.42, t)))

// --- poznámky a viněta -----------------------------------------------------------------------------------------
// Poznámky hned pod textem strany: čára 38 mm, značka kurzívou v barvě rodu.
#let pata(rod, polozky) = block(width: 100%, line(length: 38mm, stroke: 0.25mm + SEDA) + v(1.6mm)
  + polozky.map(((z, t)) => tb(8pt, 1.42, ip_(rod, z) + " " + t, fill: POPIS)).join(v(0.6mm)) + v(0.6mm))

// Koncová viněta: dvě zúžené linky (vineta.svg) a uprostřed znak rodu 6 mm.
#let vineta(rod, znak: none) = align(center, box(width: 72mm, height: 8mm, {
  ikona("vineta.svg", rod, width: 72mm, height: 8mm)
  if znak != none { place(top + left, dx: 33mm, dy: 1mm, ikona(znak, rod, width: 6mm, height: 6mm)) }
}))
