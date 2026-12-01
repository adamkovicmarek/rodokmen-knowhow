// Šablona knihy rodu (třetí zkušební sazba, 18. 11. 2026): A4, hlavní sloupec 120 mm na 11 b.,
// postranní sloupec 42 mm (glosy), obrázky přes 170 mm jako plovoucí figury, poznámky pod čarou písmeny od a v každé kapitole.
// Kapitoly (soubory .typ) generuje md_na_typst.py z rukopisů; tenhle soubor importuje hlavní soubor knihy (např. ukazka.typ) a použije ho přes `#show: kniha`.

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

// --- glosy: v textu jen značka, sázejí se v popředí strany do postranního sloupce --------------------
#let glosa(body) = [#metadata(body)<glosa>]

#let glosa_blok(body) = block(width: SIRKA_BOK, {
  set text(size: 8.5pt, fill: luma(55))
  set par(justify: false, first-line-indent: 0em, leading: 0.5em, spacing: 0.6em)
  body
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
#let obrazek(cesta, sirka, popisek) = figure(
  placement: auto,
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
      set text(size: 8.5pt, fill: luma(70))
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
      align(center, obr)
      v(1.5mm)
      popis
      if siroky [#metadata(none)<obr-k>]
    }))))
  },
)

#let podtitul(body) = {
  set par(first-line-indent: 0em, justify: false)
  block(above: 0mm, below: 9mm, text(size: 12.5pt, style: "italic", fill: luma(60), body))
}

// --- celá kniha ---------------------------------------------------------------------------------------
#let kniha(dokument) = {
  set page(
    paper: "a4",
    margin: (inside: VNITRNI, outside: VNEJSI, top: HORNI, bottom: DOLNI),
    header: context {
      let p = here().page()
      let tady = query(heading.where(level: 1)).filter(h => h.location().page() == p)
      if tady.len() > 0 { return }
      let pred = query(selector(heading.where(level: 1)).before(here()))
      let nazev = if pred.len() > 0 { upper(pred.last().body) } else { [] }
      set text(size: 8.5pt, fill: luma(100), tracking: 0.5pt)
      if calc.odd(p) [#h(1fr) #nazev] else [KNIHA RODU #h(1fr)]
    },
    footer: context {
      let p = here().page()
      set text(size: 9pt)
      if calc.odd(p) [#h(1fr) #p] else [#p #h(1fr)]
    },
    foreground: rozmisti_glosy(),
  )
  set text(font: "Libertinus Serif", size: 11pt, lang: "cs", hyphenate: true)
  set par(justify: true, leading: 0.68em, first-line-indent: 1.3em, spacing: 0.68em)
  set footnote(numbering: "a")
  set footnote.entry(gap: 0.45em, clearance: 1em)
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
    text(size: 9pt, tracking: 1.2pt, fill: luma(110))[KAPITOLA]
    v(3mm)
    block(below: 6mm, text(size: 26pt, weight: "regular", it.body))
  }
  show heading.where(level: 2): it => {
    set par(justify: false)
    block(above: 6mm, below: 2.5mm, sticky: true, text(size: 13.5pt, weight: "semibold", it.body))
  }
  dokument
}
