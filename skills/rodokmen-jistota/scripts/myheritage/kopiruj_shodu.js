// Spustit po načtení stránky „Prohlédnout shodu“. Přečte shodu skriptem cti_shodu.js (obsah vložen níže přes window.__cti)
// a vloží vlevo nahoře tlačítko „KOPIROVAT“ (200×60 px). Klik na něj (computer left_click [100,30]) zkopíruje JSON do schránky;
// pak v Bash `pbpaste`. Vrací délku JSON a jméno osoby – ořezaný výstup nástroje tak nevadí.
(() => {
  const json = window.__cti();
  const b = document.createElement('button');
  b.id = '__kop'; b.textContent = 'KOPIROVAT';
  b.style.cssText = 'position:fixed;top:0;left:0;width:200px;height:60px;z-index:2147483647;background:#ff0;font-size:20px';
  b.onclick = () => { const t = document.createElement('textarea'); t.value = json; document.body.appendChild(t); t.select();
    document.execCommand('copy'); t.remove(); b.textContent = 'OK ' + json.length; };
  document.getElementById('__kop')?.remove(); document.body.appendChild(b);
  return json.length + ' ' + JSON.parse(json).nase_osoba;
})()
