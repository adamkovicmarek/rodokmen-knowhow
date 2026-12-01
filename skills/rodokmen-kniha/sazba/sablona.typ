// Šablona knihy rodu: A4, hlavní sloupec 120 mm na 11 b., postranní sloupec 42 mm (glosy), obrázky přes 170 mm jako plovoucí
// figury, poznámky pod čarou písmeny od a v každé kapitole. Od 1. 12. 2026 nese řád prvků z ukázky podoby knihy
// (znalosti kniha-rodu.md, oddíl „Podoba strany – jeden řád prvků“): jeden druh rámečku, jedna podoba citace, glosy s heslem,
// koncová viněta, barva podle rodu, linky jedné síly.
// Kapitoly (soubory .typ) generuje md_na_typst.py z rukopisů; tenhle soubor importuje hlavní soubor knihy (např. ukazka.typ)
// a použije ho přes `#show: kniha` nebo `#show: kniha.with(rod: "rod-2")`.
// `typst compile --input bez-obrazku=1 …` vysází totéž, jen místo obrázků a SVG nechá prázdné místo téže velikosti
// (pro měření linek, výplní a barev v mereni.py).

#let VNITRNI = 20mm
#let SIRKA_TEXT = 120mm
#let MEZERA = 8mm
#let SIRKA_BOK = 42mm
#let VNEJSI = 20mm + SIRKA_BOK + MEZERA   // 70 mm
#let SIRKA_SIROKA = SIRKA_TEXT + MEZERA + SIRKA_BOK   // 170 mm
#let HORNI = 24mm
#let DOLNI = 26mm
#let MAX_VYSKA_OBR = 205mm   // obrázek + popisek se vejde do sazebního obrazce (297 − 24 − 26 = 247 mm)
#let MEZI_GLOSAMI = 3mm

// --- barvy: jediné, které kniha smí mít (mereni.py je čte odsud) ------------------------------------------
#let INKOUST = rgb("#26221c")   // text
#let SEDA = rgb("#6b6459")      // popisky, záhlaví, čísla stran, pramen citace
#let LINKA = rgb("#d9cfbd")     // vlasová linka pod nadpisem rámečku a pod záhlavím
// Barvy rodů: jména si uživatel přepíše tady (jedno místo); rukopis je volá hlavičkou `rod: <jméno>`.
#let BARVY_RODU = (
  "rod-1": rgb("#7a2e2e"),
  "rod-2": rgb("#2f5d46"),
  "rod-3": rgb("#2f4b6b"),
  "rod-4": rgb("#8a5a1e"),
  "rod-5": rgb("#5c5a34"),
  "rod-6": rgb("#5a3f6b"),
  "rod-7": rgb("#3f7a7a"),
  "rod-8": rgb("#8a3f5c"),
  "neutral": rgb("#4a443a"),
)

// --- linky: dvě síly a nic jiného -------------------------------------------------------------------------
#let SILA = 0.25mm   // záhlaví, linka glosy, obrys rámečku
#let VLAS = 0.18mm   // vlasová linka: pod nadpisem rámečku, oddělovač poznámek pod čarou (viněta má 0,2 mm v kresbě)

#let BEZ_OBRAZKU = sys.inputs.at("bez-obrazku", default: "0") == "1"

#let barva_rodu(jmeno) = {
  if jmeno not in BARVY_RODU {
    panic("Rod „" + jmeno + "“ není v BARVY_RODU; povolená jména: " + BARVY_RODU.keys().join(", "))
  }
  BARVY_RODU.at(jmeno)
}

#let rod_knihy = state("rod-knihy", BARVY_RODU.at("neutral"))
#let rod_kapitoly = state("rod-kapitoly", none)   // none = platí barva knihy

// Barva rodu v místě volání (potřebuje context).
#let barva_tady() = {
  let r = rod_kapitoly.get()
  if r == none { rod_knihy.get() } else { r }
}

// Obrázek, nebo v sazbě bez obrázků prázdné místo téže velikosti.
#let obr_nebo_misto(obr) = if BEZ_OBRAZKU {
  let s = measure(obr)
  box(width: s.width, height: s.height)
} else { obr }

// --- glosy a znaky na okraji: v textu jen značka, sázejí se v popředí strany do postranního sloupce ---------
#let glosa(heslo: none, body) = context [#metadata((druh: "glosa", heslo: heslo, body: body, barva: barva_tady()))<glosa>]

#let vypravi(body) = context [#metadata((druh: "vypravi", heslo: [Vypráví rodina], body: body, barva: barva_tady()))<glosa>]

// Znak obce, panství, župy nebo útvaru: patří k nadpisu, stojí na okraji vedle něj; popisek říká roky platnosti.
#let znak(cesta, popisek) = context [#metadata((druh: "znak", cesta: cesta, body: popisek, barva: barva_tady()))<glosa>]

#let glosa_blok(m) = block(width: SIRKA_BOK, {
  set par(justify: false, first-line-indent: 0em, leading: 0.5em, spacing: 0.6em)
  if m.druh == "znak" {
    set align(center)
    obr_nebo_misto(image(m.cesta, height: 13mm))
    v(0.8mm)
    text(size: 7pt, fill: SEDA, m.body)
  } else {
    set text(size: 8.5pt, fill: INKOUST)
    line(length: SIRKA_BOK, stroke: SILA + m.barva)
    v(1.4mm, weak: false)
    if m.heslo != none {
      text(size: 9.4pt, fill: m.barva, tracking: 0.04em, smallcaps(m.heslo))
      if m.druh == "vypravi" { parbreak() } else { h(0.5em) }
    }
    if m.druh == "vypravi" { emph(m.body) } else { m.body }
  }
})

// Rozmístění glos na straně: každá začíná u svého odstavce, neleze do předchozí glosy ani do širokého obrázku;
// co by přeteklo dolní okraj, se posune nahoru.
#let rozmisti_glosy() = context {
  let p = here().page()
  let x = if calc.odd(p) { VNITRNI + SIRKA_TEXT + MEZERA } else { 20mm }
  let spodek = page.height - DOLNI
  let znacky = query(<glosa>).filter(m => m.location().page() == p)
  if znacky.len() == 0 { return }
  let zac = query(<obr-z>).filter(m => m.location().page() == p).map(m => m.location().position().y)
  let kon = query(<obr-k>).filter(m => m.location().page() == p).map(m => m.location().position().y)
  let prekazky = zac.zip(kon)
  let polozky = ()
  let dole = 0pt
  for m in znacky {
    let blok = glosa_blok(m.value)
    let h = measure(blok).height
    let y = calc.max(m.location().position().y - 2.5mm, dole + MEZI_GLOSAMI, HORNI)
    for (a, b) in prekazky {
      if y < b + MEZI_GLOSAMI and y + h > a - MEZI_GLOSAMI { y = b + MEZI_GLOSAMI }
    }
    polozky.push((y: y, h: h, blok: blok))
    dole = y + h
  }
  // zpětný průchod: nic pod dolní okraj
  let strop = spodek
  let upravene = ()
  for it in polozky.rev() {
    let y = calc.min(it.y, strop - it.h)
    upravene.push((..it, y: y))
    strop = y - MEZI_GLOSAMI
  }
  for it in upravene.rev() {
    place(top + left, dx: x, dy: it.y, it.blok)
    [#metadata((strana: p, y: it.y, h: it.h, x: x))<glosa-sazba>]
  }
}

// --- obrázky: plovoucí figura; široký (přes 120 mm) vybíhá do postranního sloupce na vnější straně ----------
// `plovouci: false` obrázek ukotví na místo v textu (např. pod nadpis oddílu, ke kterému patří);
// ukotvená figura nemá odstup od textu (clearance platí jen pro plovoucí), proto blok s odstupem 1,5em jako u plovoucí.
#let obrazek_figura(cesta, sirka, popisek, plovouci) = figure(
  placement: if plovouci { auto } else { none },
  kind: "obrazek",
  supplement: none,
  numbering: none,
  gap: 0pt,
  context {
    let p = here().page()
    let siroky = sirka > SIRKA_TEXT
    let w = calc.min(sirka, SIRKA_SIROKA)
    let dx = if siroky and calc.even(p) { -(SIRKA_BOK + MEZERA) } else { 0pt }
    let popis = block(width: w, {
      set text(size: 8.5pt, fill: INKOUST)
      set par(justify: false, first-line-indent: 0em, leading: 0.5em)
      align(left, popisek)
    })
    let hp = measure(popis).height
    let obr = image(cesta, width: w)
    let hi = measure(obr).height
    let obr = if hi + hp + 1.5mm > MAX_VYSKA_OBR { image(cesta, height: MAX_VYSKA_OBR - hp - 1.5mm) } else { obr }
    let poz = here().position()
    let wo = measure(obr).width
    let ho = measure(obr).height
    [#metadata((strana: p, x: poz.x + dx + (w - wo) / 2, y: poz.y, w: wo, h: ho + 1.5mm + hp, w_popis: w, x_popis: poz.x + dx))<obr-sazba>]
    // figura obsah centruje; 170mm blok v 120mm sloupci by vyjel o 25 mm doleva – proto zarovnat vlevo
    align(left, block(width: SIRKA_TEXT, move(dx: dx, block(width: w, {
      if siroky [#metadata(none)<obr-z>]
      align(center, obr_nebo_misto(obr))
      v(1.5mm)
      popis
      if siroky [#metadata(none)<obr-k>]
    }))))
  },
)
#let obrazek(cesta, sirka, popisek, plovouci: true) = {
  let f = obrazek_figura(cesta, sirka, popisek, plovouci)
  if plovouci { f } else { block(above: 1.5em, below: 1.5em, f) }
}

// Blok přes 170 mm (sloupec + mezera + postranní sloupec), na sudé straně vybíhá doleva.
#let siroky_blok(obsah) = context {
  let dx = if calc.even(here().page()) { -(SIRKA_BOK + MEZERA) } else { 0pt }
  align(left, block(width: SIRKA_TEXT, move(dx: dx, block(width: SIRKA_SIROKA, obsah))))
}

#let podtitul_blok(body) = {
  set par(first-line-indent: 0em, justify: false)
  block(above: 0mm, below: 9mm, text(size: 12.5pt, style: "italic", fill: SEDA, body))
}
#let podtitul = podtitul_blok   // starší název; kapitola() má parametr téhož jména

// --- prvky řádu podoby knihy --------------------------------------------------------------------------------

// Začátek kapitoly: vždy stejný (název, podtitul kurzívou). Barva rodu kapitoly: `rod` (jméno z BARVY_RODU),
// bez něj barva z `kniha(rod:)`. Vkládá nadpis úrovně 1 – z něj berou název záhlaví stran.
#let kapitola(nazev, podtitul: none, rod: none) = {
  pagebreak(weak: true)
  rod_kapitoly.update(if rod == none { none } else { barva_rodu(rod) })
  heading(level: 1, nazev)
  if podtitul != none { podtitul_blok(podtitul) }
}

// První odstavec kapitoly: iniciála v barvě rodu, první slova (nejvýš tři) kapitálkami, pak zbytek odstavce.
#let iniciala(slova, zbytek) = context {
  let b = barva_tady()
  let znaky = slova.clusters()
  par(first-line-indent: 0em)[#box(text(size: 26pt, fill: b, top-edge: "cap-height", bottom-edge: "baseline", znaky.first()))#smallcaps(znaky.slice(1).join(default: ""))#zbytek]
}

// Citace z listiny: jediná podoba. Odsazený blok, originál kurzívou 10,6 b., pod ním překlad, pod ním pramen 8 b.;
// bez linky, znaku a rámečku.
#let citat(orig, preklad: none, pramen: none) = block(above: 4.5mm, below: 4.5mm, inset: (left: 7mm, right: 7mm), width: 100%, {
  set par(first-line-indent: 0em, justify: false, leading: 0.5em, spacing: 1.2mm)
  text(size: 10.6pt, style: "italic", orig)
  if preklad != none { parbreak(); text(size: 9.4pt, preklad) }
  if pramen != none { parbreak(); text(size: 8pt, fill: SEDA, [— #pramen]) }
})

// Rámeček: jediný druh. Jedna linka 0,25 mm v barvě rodu, bez výplně, nadpis kapitálkami s vlasovou linkou.
// Na straně nejvýš jeden (hlídá mereni.py); patří do něj tabulka nebo přehled, ne běžný text.
#let ramecek(nadpis, body) = context {
  let b = barva_tady()
  block(width: 100%, stroke: SILA + b, inset: (x: 4.6mm, top: 2.4mm, bottom: 2.6mm), above: 5mm, below: 5mm, breakable: false, {
    set par(first-line-indent: 0em, justify: false, leading: 0.5em, spacing: 1.4mm)
    set text(size: 8.8pt)
    block(below: 1.6mm, {
      text(size: 9.4pt, fill: b, tracking: 0.06em, smallcaps(nadpis))
      v(0.9mm, weak: false)
      line(length: 100%, stroke: VLAS + LINKA)
    })
    body
  })
}

// Řádky tabulky v rámečku: první buňka v barvě rodu.
#let ramecek_tabulka(radky) = context {
  let b = barva_tady()
  let cols = calc.max(..radky.map(r => r.len()))
  grid(
    columns: (auto,) + (1fr,) * (cols - 1),
    column-gutter: 3mm,
    row-gutter: 1.2mm,
    ..radky.map(r => r.enumerate().map(((i, c)) => if i == 0 { text(fill: b, c) } else { c }) + ((none,) * (cols - r.len()))).flatten(),
  )
}

// Rodinný list: karta manželů s daty, domem a sňatkem; kreslí týž rámeček (počítá se do stropu jednoho na stranu).
#let rodinny_list(muz, zena, snatek: none, dum: none, deti: ()) = context {
  let b = barva_tady()
  ramecek([Rodinný list], {
    grid(columns: (1fr, 9mm, 1fr), muz, align(center, text(size: 12pt, fill: b, [⚭])), zena)
    if snatek != none or dum != none or deti.len() > 0 {
      v(1.2mm)
      line(length: 100%, stroke: VLAS + LINKA)
      v(0.6mm)
      if snatek != none [⚭ #snatek]
      if dum != none { parbreak(); [Dům: #dum] }
      if deti.len() > 0 { parbreak(); [Děti: #deti.join([; ])] }
    }
  })
}

// Koncová viněta kapitoly: dvě zúžené linky (vineta.svg) v barvě rodu, uprostřed znak rodu (nepovinný). Znak v SVG
// kreslený barvou `currentColor` dostane barvu rodu stejně jako linky; jiný obrázek se vloží, jak je.
#let vineta(znak: none) = context {
  let b = barva_tady()
  let kresba = read("vineta.svg").replace("currentColor", b.to-hex())
  block(above: 8mm, width: 100%, align(center, box(width: 72mm, height: 8mm, {
    obr_nebo_misto(image(bytes(kresba), format: "svg", width: 72mm, height: 8mm))
    if znak != none {
      let obr = if lower(znak).ends-with(".svg") {
        image(bytes(read(znak).replace("currentColor", b.to-hex())), format: "svg", height: 6mm)
      } else { image(znak, height: 6mm) }
      place(center + horizon, obr_nebo_misto(obr))
    }
  })))
}

// Začátek části knihy: nová strana, název, mapa tehdejšího státu přes 170 mm a tři údaje o době (pole dvojic (heslo, text)).
// Část má barvu knihy: barva předchozí kapitoly se tu ruší.
#let cast(nazev, mapa: none, fakta: ()) = {
  pagebreak(weak: true)
  rod_kapitoly.update(none)
  [#metadata(none)<cast-strana>]
  context {
    let b = barva_tady()
    set par(first-line-indent: 0em, justify: false)
    v(10mm)
    siroky_blok(align(center, text(size: 32pt, fill: b, nazev)))
    v(6mm)
    if mapa != none {
      let obr = image(mapa, width: SIRKA_SIROKA)
      let obr = if measure(obr).height > 150mm { image(mapa, height: 150mm) } else { obr }
      siroky_blok(align(center, obr_nebo_misto(obr)))
      v(5mm)
    }
    if fakta.len() > 0 {
      siroky_blok(grid(
        columns: (1fr,) * fakta.len(),
        column-gutter: 5mm,
        ..fakta.map(((heslo, text_)) => {
          set par(leading: 0.5em)
          text(size: 9.8pt, fill: b, tracking: 0.06em, smallcaps(heslo))
          linebreak()
          text(size: 8.8pt, text_)
        }),
      ))
    }
  }
}

// Cesta k autorovi: řádek jmen od předka k autorovi knihy pod nadpisem kapitoly rodu. Prvek pole je jméno, nebo
// dvojice ("⚭", jméno), když se jméno připojuje sňatkem.
#let cesta(jmena) = context {
  let b = barva_tady()
  block(above: 0mm, below: 5mm, {
    set par(first-line-indent: 0em, justify: false)
    set text(size: 9pt)
    text(style: "italic", fill: b)[Cesta k autorovi knihy:]
    for (i, j) in jmena.enumerate() {
      let (spoj, jmeno) = if type(j) == array { j } else { ("–", j) }
      if i > 0 { text(fill: SEDA, [ #spoj ]) } else [ ]
      if i == jmena.len() - 1 { box(text(fill: b, tracking: 0.04em, smallcaps(jmeno))) } else { box(jmeno) }
    }
  })
}

// Osa doby: prostý seznam let; události rodiny kurzívou, bez podbarvení. Prvek: (rok: "1848", text: [...], rodina: false).
#let osa(polozky) = context {
  let b = barva_tady()
  block(above: 2mm, below: 3mm, {
    set par(first-line-indent: 0em, justify: false, leading: 0.5em)
    if polozky.any(p => p.rodina) {
      block(below: 1.5mm, text(size: 8.3pt, fill: SEDA)[Kurzívou jsou události naší rodiny.])
    }
    grid(
      columns: (12mm, 1fr),
      row-gutter: 1.3mm,
      ..polozky.map(p => (text(size: 9.4pt, fill: b, p.rok), text(size: 9.4pt, if p.rodina { emph(p.text) } else { p.text }))).flatten(),
    )
  })
}

// --- celá kniha ---------------------------------------------------------------------------------------
#let kniha(rod: "neutral", dokument) = {
  set page(
    paper: "a4",
    margin: (inside: VNITRNI, outside: VNEJSI, top: HORNI, bottom: DOLNI),
    header: context {
      let p = here().page()
      let tady = query(heading.where(level: 1)).filter(h => h.location().page() == p)
      let cast_tady = query(<cast-strana>).filter(m => m.location().page() == p)
      if tady.len() > 0 or cast_tady.len() > 0 { return }
      let pred = query(selector(heading.where(level: 1)).before(here()))
      let nazev = if pred.len() > 0 { upper(pred.last().body) } else { [] }
      let dx = if calc.even(p) { -(SIRKA_BOK + MEZERA) } else { 0pt }
      move(dx: dx, block(width: SIRKA_SIROKA, {
        set text(size: 8.5pt, tracking: 0.5pt)
        if calc.odd(p) [#h(1fr) #text(fill: barva_tady(), nazev)] else [#text(fill: SEDA)[KNIHA RODU] #h(1fr)]
        v(1.6mm, weak: false)
        line(length: 100%, stroke: SILA + LINKA)
      }))
    },
    footer: context {
      let p = here().page()
      set text(size: 9pt, fill: SEDA)
      if calc.odd(p) [#h(1fr) #p] else [#p #h(1fr)]
    },
    foreground: rozmisti_glosy(),
  )
  set text(font: "Libertinus Serif", size: 11pt, lang: "cs", hyphenate: true, fill: INKOUST)
  set par(justify: true, leading: 0.68em, first-line-indent: 1.3em, spacing: 0.68em)
  set footnote(numbering: "a")
  set footnote.entry(gap: 0.45em, clearance: 1em, separator: line(length: 38mm, stroke: VLAS + SEDA))
  show footnote.entry: it => {
    set text(size: 8.5pt)
    set par(first-line-indent: 0em, leading: 0.5em, justify: true)
    it
  }
  show heading.where(level: 1): it => {
    pagebreak(weak: true)
    counter(footnote).update(0)
    set par(first-line-indent: 0em, justify: false)
    v(18mm)
    text(size: 9pt, tracking: 1.2pt, fill: SEDA)[KAPITOLA]
    v(3mm)
    block(below: 6mm, context text(size: 26pt, weight: "regular", fill: barva_tady(), it.body))
  }
  show heading.where(level: 2): it => {
    set par(justify: false)
    block(above: 6mm, below: 2.5mm, sticky: true, context text(size: 13.5pt, weight: "semibold", fill: barva_tady(), it.body))
  }
  rod_knihy.update(barva_rodu(rod))
  dokument
}
