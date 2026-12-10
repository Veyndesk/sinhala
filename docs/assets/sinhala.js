/* Sinhala Tools by Veyndesk — transliteration engine + shared UI helpers.
 * Singlish (phonetic, QWERTY) <-> Sinhala Unicode. Runs entirely in the browser.
 * Exposes window.SI = { toSinhala, toSinglish, CONS, VOWELS, ... } and window.UI helpers.
 */
(() => {
  'use strict';
  const HAL = '්', ZWJ = '‍';

  // Consonants: Singlish key -> Sinhala letter. Order does not matter; longest match wins.
  const CONS = [
    ['k', 'ක'], ['kh', 'ඛ'], ['K', 'ඛ'], ['g', 'ග'], ['gh', 'ඝ'], ['G', 'ඝ'], ['zg', 'ඟ'], ['zN', 'ඞ'],
    ['ch', 'ච'], ['c', 'ච'], ['chh', 'ඡ'], ['C', 'ඡ'], ['j', 'ජ'], ['jh', 'ඣ'], ['J', 'ඣ'],
    ['ny', 'ඤ'], ['zn', 'ඤ'], ['gn', 'ඥ'], ['kn', 'ඥ'], ['zj', 'ඦ'],
    ['t', 'ට'], ['T', 'ඨ'], ['d', 'ඩ'], ['D', 'ඪ'], ['zD', 'ඬ'], ['N', 'ණ'],
    ['th', 'ත'], ['Th', 'ථ'], ['dh', 'ද'], ['Dh', 'ධ'], ['n', 'න'], ['zd', 'ඳ'],
    ['p', 'ප'], ['ph', 'ඵ'], ['P', 'ඵ'], ['b', 'බ'], ['bh', 'භ'], ['B', 'භ'], ['m', 'ම'], ['zb', 'ඹ'],
    ['y', 'ය'], ['r', 'ර'], ['l', 'ල'], ['v', 'ව'], ['w', 'ව'], ['V', 'ව'], ['W', 'ව'],
    ['sh', 'ශ'], ['Sh', 'ෂ'], ['S', 'ෂ'], ['s', 'ස'], ['h', 'හ'], ['L', 'ළ'], ['f', 'ෆ'], ['F', 'ෆ'],
    ['q', 'ක'], ['x', null], // x is handled as anusvara
  ].filter(([, v]) => v);

  // Independent vowels and their dependent signs.
  const VOWELS = [
    ['a', 'අ', ''], ['aa', 'ආ', 'ා'], ['A', 'ඇ', 'ැ'], ['Aa', 'ඈ', 'ෑ'], ['AA', 'ඈ', 'ෑ'], ['ae', 'ඇ', 'ැ'], ['aae', 'ඈ', 'ෑ'],
    ['i', 'ඉ', 'ි'], ['ii', 'ඊ', 'ී'], ['I', 'ඊ', 'ී'], ['u', 'උ', 'ු'], ['uu', 'ඌ', 'ූ'], ['U', 'ඌ', 'ූ'],
    ['e', 'එ', 'ෙ'], ['ee', 'ඒ', 'ේ'], ['E', 'ඒ', 'ේ'], ['ai', 'ඓ', 'ෛ'], ['o', 'ඔ', 'ො'], ['oo', 'ඕ', 'ෝ'], ['O', 'ඕ', 'ෝ'],
    ['au', 'ඖ', 'ෞ'], ['R', 'ඍ', 'ෘ'], ['RR', 'ඎ', 'ෲ'],
  ];
  const SPECIAL = [['x', 'ං'], ['H', 'ඃ']];

  const consMap = new Map(CONS), vowMap = new Map(VOWELS.map(([k, i, s]) => [k, { i, s }])), specMap = new Map(SPECIAL);
  const maxLen = (m) => Math.max(...[...m.keys()].map((k) => k.length));
  const CMAX = maxLen(consMap), VMAX = maxLen(vowMap);

  function matchAt(str, i, map, max, exact) {
    for (let n = Math.min(max, str.length - i); n > 0; n--) {
      const key = str.substr(i, n);
      if (map.has(key)) return [key, map.get(key)];
    }
    // Forgive a capitalised first letter ("Mama") when the capital has no meaning of its own.
    const c = str[i];
    if (!exact && c && c !== c.toLowerCase()) {
      const low = c.toLowerCase() + str.substr(i + 1, max - 1);
      for (let n = Math.min(max, low.length); n > 0; n--) {
        const key = low.substr(0, n);
        if (map.has(key) && !map.has(c + key.slice(1))) return [str.substr(i, n), map.get(key)];
      }
    }
    return null;
  }

  /** Singlish -> Sinhala Unicode. Text inside {curly braces} is kept as typed. */
  function toSinhala(input) {
    let out = '', i = 0;
    const s = String(input);
    while (i < s.length) {
      if (s[i] === '{') { const j = s.indexOf('}', i); if (j > i) { out += s.slice(i + 1, j); i = j + 1; continue; } }
      const up = s[i] !== s[i].toLowerCase();
      // A capital that means a vowel or sign on its own (R, H, A, E, I, O, U) is never folded to a consonant.
      const capVowel = up && !matchAt(s, i, consMap, CMAX, true) && (matchAt(s, i, vowMap, VMAX, true) || specMap.has(s[i]));
      const cm = capVowel ? null : matchAt(s, i, consMap, CMAX);
      if (cm) {
        let [key, letter] = cm; i += key.length;
        // rakaransaya / yansaya: consonant + r|y + vowel  ->  C්‍ර / C්‍ය
        const nx = s[i];
        if ((nx === 'r' || nx === 'y') && key !== 'r' && key !== 'y') {
          const after = matchAt(s, i + 1, vowMap, VMAX);
          if (after && !(nx === 'r' && s.substr(i, 2) === 'rr')) {
            letter += HAL + ZWJ + (nx === 'r' ? 'ර' : 'ය'); i += 1;
          }
        }
        const vm = matchAt(s, i, vowMap, VMAX);
        if (vm) { out += letter + vm[1].s; i += vm[0].length; }
        else { out += letter + HAL; }
        continue;
      }
      const vm = matchAt(s, i, vowMap, VMAX);
      if (vm) { out += vm[1].i; i += vm[0].length; continue; }
      if (specMap.has(s[i])) { out += specMap.get(s[i]); i++; continue; }
      out += s[i]; i++;
    }
    return out;
  }

  // ---------- Sinhala -> Singlish (round-trips with toSinhala) ----------
  const preferred = {};
  // first key listed for each letter is the canonical one
  for (const [k, v] of CONS) if (!(v in preferred)) preferred[v] = k;
  Object.assign(preferred, { 'ඛ': 'kh', 'ඝ': 'gh', 'ඡ': 'chh', 'ඣ': 'jh', 'ඵ': 'ph', 'භ': 'bh', 'ව': 'v', 'ෂ': 'Sh', 'ෆ': 'f', 'ච': 'ch', 'ඤ': 'ny', 'ඥ': 'gn' });
  const indep = {}, signs = {};
  for (const [k, i, s] of VOWELS) { if (!(i in indep)) indep[i] = k; if (s && !(s in signs)) signs[s] = k; }
  const specRev = { 'ං': 'x', 'ඃ': 'H' };

  function toSinglish(input) {
    const s = String(input).replace(/‌/g, '');
    let out = '';
    for (let i = 0; i < s.length; i++) {
      const ch = s[i];
      if (preferred[ch]) {
        let k = preferred[ch];
        const nx = s[i + 1];
        if (nx === HAL) {
          // C්‍ර / C්‍ය are written Cr / Cy, plain hal is just the consonant
          if (s[i + 2] === ZWJ && (s[i + 3] === 'ර' || s[i + 3] === 'ය')) {
            k += s[i + 3] === 'ර' ? 'r' : 'y'; i += 3;
            const sg = s[i + 1];
            if (signs[sg] !== undefined) { k += signs[sg]; i++; } else if (sg === HAL) { i++; } else k += 'a';
          } else { i++; if (s[i + 1] === ZWJ) i++; }
          out += k; continue;
        }
        if (signs[nx] !== undefined && nx !== undefined && nx !== '') { out += k + signs[nx]; i++; continue; }
        // a following consonant that starts with a vowel-like key needs no separator
        out += k + 'a'; continue;
      }
      if (indep[ch]) { out += indep[ch]; continue; }
      if (specRev[ch]) { out += specRev[ch]; continue; }
      if (ch === ZWJ || ch === HAL) continue;
      out += ch;
    }
    return out;
  }

  /** Legacy FM Abhaya clean-up applied after the table converter (see fm.js). */
  function fixUnicode(t) {
    return t
      .replace(/‍්/g, '්')                                   // ZWJ before hal
      .replace(/([ක-ෆ])([ා-ෟ])්‍([රය])/g, '$1්‍$3$2') // sign before rakaransaya
      .replace(/්්/g, '්');
  }

  /** Grapheme-aware counts for Sinhala + English text. */
  function stats(text) {
    const t = String(text);
    const seg = typeof Intl !== 'undefined' && Intl.Segmenter ? new Intl.Segmenter('si', { granularity: 'grapheme' }) : null;
    const graphemes = seg ? [...seg.segment(t)].map((x) => x.segment) : [...t];
    const letters = graphemes.filter((g) => /[඀-෿a-zA-Z0-9]/.test(g)).length;
    const sinhalaLetters = graphemes.filter((g) => /[඀-෿]/.test(g)).length;
    const words = (t.match(/[඀-෿‍a-zA-Z0-9'’-]+/g) || []);
    const sinhalaWords = words.filter((w) => /[඀-෿]/.test(w)).length;
    const sentences = (t.split(/[.!?।\n]+/).filter((x) => x.trim().length)).length;
    const paragraphs = t.split(/\n\s*\n/).filter((x) => x.trim()).length;
    return {
      words: words.length, sinhalaWords, englishWords: words.length - sinhalaWords,
      letters, sinhalaLetters, characters: graphemes.length, charactersNoSpaces: graphemes.filter((g) => !/\s/.test(g)).length,
      codepoints: [...t].length, sentences, paragraphs, readingMin: Math.max(words.length ? 1 : 0, Math.round(words.length / 180)),
    };
  }

  window.SI = { toSinhala, toSinglish, fixUnicode, stats, CONS, VOWELS, SPECIAL, HAL, ZWJ };

  // ---------- shared UI helpers ----------
  const $ = (id) => document.getElementById(id);
  const root = document.documentElement;
  try { const t = localStorage.getItem('theme'); if (t) root.dataset.theme = t; } catch {}
  document.addEventListener('click', (e) => {
    if (!e.target.closest('#themeBtn')) return;
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    root.dataset.theme = dark ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
  });
  document.addEventListener('DOMContentLoaded', () => { const y = $('year'); if (y) y.textContent = new Date().getFullYear(); });
  let tt;
  function toast(msg) { const t = $('toast'); if (!t) return; t.textContent = msg; t.classList.add('show'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('show'), 1700); }
  async function copy(text, label = 'Text') {
    if (!text) { toast('Nothing to copy yet'); return; }
    try { await navigator.clipboard.writeText(text); toast(label + ' copied'); }
    catch { const a = document.createElement('textarea'); a.value = text; a.style.position = 'fixed'; a.style.opacity = '0'; document.body.appendChild(a); a.select();
      try { document.execCommand('copy'); toast(label + ' copied'); } catch { toast('Copy failed'); } a.remove(); }
  }
  function download(text, name) {
    const b = new Blob(['﻿' + text], { type: 'text/plain;charset=utf-8' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = name; document.body.appendChild(a); a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }
  function draft(key, el) { // remember the textarea between visits (this browser only)
    try { const v = localStorage.getItem(key); if (v && !el.value) el.value = v; } catch {}
    el.addEventListener('input', () => { try { localStorage.setItem(key, el.value); } catch {} });
  }
  window.UI = { $, toast, copy, download, draft };
})();
