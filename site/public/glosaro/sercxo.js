'use strict';
// Serĉo en la glosaro: filtras la vicojn laŭ ĉiuj tri lingvoj. Sen JS la serĉkampo restas kaŝita kaj la tabelo plena.
// Supersignoj ne gravas (sako = ŝako), la x-sistemo funkcias (sxako = ŝako), ё = е.
(() => {
  const kampo = document.getElementById('sercxo');
  const stato = document.getElementById('sercxo-stato');
  const toc = document.querySelector('.glosaro .toc');
  if (!kampo || !stato || !toc) return;

  const senSignoj = (t) => t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[\s\u2010-\u2015-]+/g, ' ').trim();
  const normigi = (t) => senSignoj(t.toLowerCase().replace(/([cghjsu])x/g, '$1'));

  // la difinoj kaj tabuloj ne partoprenas: alie «damo» trovus duonon de la tabelo
  const cxelo = (c) => {
    const k = c.cloneNode(true);
    k.querySelectorAll('.difino, .tabuleto').forEach((e) => e.remove());
    return senSignoj(k.textContent);
  };

  const sekcioj = [...document.querySelectorAll('.glosaro tbody')].map((el) => ({
    el, vicoj: [...el.querySelectorAll('tr:not(.grupo)')].map((tr) => (
      { tr, t: [...tr.cells].map(cxelo).join(' | ') })),
  }));

  function filtri() {
    const vortoj = normigi(kampo.value).split(' ').filter(Boolean);
    let n = 0;
    for (const s of sekcioj) {
      let videblaj = 0;
      for (const v of s.vicoj) {
        const jes = vortoj.every((w) => v.t.includes(w));
        v.tr.hidden = !jes;
        if (jes) videblaj += 1;
      }
      s.el.hidden = !videblaj;
      n += videblaj;
    }
    toc.hidden = vortoj.length > 0;
    stato.textContent = !vortoj.length ? '' : n ? `Trovitaj terminoj: ${n}` : 'Neniu termino trovita.';
  }

  kampo.addEventListener('input', filtri);
  kampo.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape' && kampo.value) { ev.preventDefault(); kampo.value = ''; filtri(); }
  });
  // ligilo al termino (#forko), dum la filtrilo kaŝas ĝin: montru ĉion
  addEventListener('hashchange', () => {
    if (!kampo.value) return;
    kampo.value = '';
    filtri();
    document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
  });
  kampo.closest('.sercxo').hidden = false;
  if (kampo.value) filtri();   // la retumilo restarigis la tekston post «reen»
})();
