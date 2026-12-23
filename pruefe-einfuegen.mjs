// Prüft einfuegen.js ohne Browser: node pruefe-einfuegen.mjs. Nur Bilder dürfen abgefangen werden, alles andere bleibt unberührt.
import {readFileSync} from 'node:fs'; import assert from 'node:assert';
const daten = d => ({types: d.types, getData: t => d[t] ?? ''}), png = {types: ['image/png'], getType: async () => new Blob(['x'])};
class DataTransfer { files = []; items = {add: f => this.files.push(f)}; }
class ClipboardEvent { constructor(art, o) { Object.assign(this, o); } }
async function einfuegen(ablage, d, echt = true) {
  let hoert, gehalten = false, nachgereicht;
  const ziel = {dispatchEvent: e => { nachgereicht = e; return false; }};
  new Function('addEventListener', 'navigator', 'DataTransfer', 'ClipboardEvent', readFileSync(new URL('overlay/usr/share/neonkern/einfuegen.js', import.meta.url), 'utf8'))(
    (_, f) => hoert = f, {clipboard: {read: async () => ablage}}, DataTransfer, ClipboardEvent);
  await hoert({clipboardData: daten(d), isTrusted: echt, composedPath: () => [ziel], preventDefault: () => gehalten = true, stopImmediatePropagation() {}});
  return [gehalten, nachgereicht?.clipboardData.files[0]?.name];
}
const frei = [false, undefined];
assert.deepEqual(await einfuegen([png], {types: []}), [true, 'image.png'], 'Knips und Bilddatei');
assert.deepEqual(await einfuegen([png], {types: ['text/uri-list', 'text/html'], 'text/html': '<img src="x">'}), [true, 'image.png'], 'Bild kopieren');
assert.deepEqual(await einfuegen([png], {types: []}, false), frei, 'eigenes Ereignis nicht noch einmal');
assert.deepEqual(await einfuegen([], {types: [], 'text/plain': 'Text'}), frei, 'Text, den der Browser nicht ausweist');
assert.deepEqual(await einfuegen([], {types: ['text/plain'], 'text/plain': 'Text'}), frei, 'Text');
assert.deepEqual(await einfuegen([png], {types: ['text/html'], 'text/html': '<table>A1</table>'}), frei, 'Tabelle mit Bild dabei');
assert.deepEqual(await einfuegen([], {types: ['text/html', 'text/uri-list'], 'text/html': '<a href="x">y</a>'}), frei, 'Link');
assert.deepEqual(await einfuegen([], {types: ['text/uri-list']}), frei, 'andere Dateien');
console.log('Einfügen in Ordnung');
