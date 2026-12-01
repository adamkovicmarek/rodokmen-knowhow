// Spustit v kartě se stránkou „Prohlédnout shodu“ (MyHeritage, match-compare) přes javascript_tool.
// Vrací JSON jedné shody (naše osoba, cizí strom, fakta, příbuzní) – vstup pro vlastní převodník do fronty k ověření.
// Nic nekliká, jen čte text. Adresu vrací bez parametrů (rozšíření výstup s ?&= zahodí).
(() => {
  const q = (el, a) => el ? el.querySelector(`[data-automations="${a}"]`) : null;
  const t = el => el ? el.innerText.replace(/\s+/g, ' ').trim() : '';
  const fakta = [...document.querySelectorAll('[data-automations="fact_row"]')].map(r => ({
    pole: t(q(r, 'fact_description')).replace(/:$/, ''),
    nase: t(q(r, 'fact_value')),
    cizi: t(q(r, 'fact_other_value')),
    stav: t(q(r, 'fact_label')),
  }));
  const popis = (b, a) => {
    const jm = q(b, a);
    if (!jm) return {};
    const pp = [...b.querySelectorAll('p')].map(t).filter(x => x && x !== t(jm));
    return { jmeno: t(jm), vztah: pp[0] || '', udalosti: pp.slice(1) };
  };
  const pribuzni = [...document.querySelectorAll('[data-automations="individual_row"]')].map(r => {
    const bn = q(r, 'individual'), bc = q(r, 'other_individual');
    return { nase: popis(bn, 'individual_name'), cizi: popis(bc, 'other_individual_name'), stav: t(q(bc, 'individual_label')) };
  });
  const m = document.body.innerText.match(/byla nalezena v (.+?) spravovan/);
  const roky = [...document.querySelectorAll('p')].find(p => (p.getAttribute('ng-bind') || '').includes('mainIndividual.birthAndDeathText'));
  return JSON.stringify({
    url: location.origin + location.pathname,
    nase_osoba: t(q(document, 'main_individual_name')),
    nase_roky: t(roky),
    cizi_strom: m ? m[1].trim() : '',
    spravce: t(q(document, 'site_manager_name')),
    fakta, pribuzni,
  });
})()
