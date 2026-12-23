// Der Browser (WebKitGTK, webkit.org/b/271957) verschweigt Webseiten, dass ein Bild eingefügt wurde.
// Über navigator.clipboard ist es beim Einfügen lesbar. Die Seite bekommt es hier als gewohntes Einfügen nachgereicht.
addEventListener('paste', async e => {
  const {types} = e.clipboardData, html = e.clipboardData.getData('text/html');
  // Ein Bild liegt ohne Text vor (Knips, Bilddatei) oder wurde im Browser mit „Bild kopieren“ geholt. Alles andere bleibt unberührt.
  const bild = html ? html.includes('<img') && types.includes('text/uri-list') : !types.length && !e.clipboardData.getData('text/plain');
  if (!bild || !e.isTrusted || !navigator.clipboard) return;
  const ziel = e.composedPath()[0], inhalt = navigator.clipboard.read(), d = new DataTransfer();
  e.preventDefault(); e.stopImmediatePropagation();
  for (const i of await inhalt) if (i.types.includes('image/png')) d.items.add(new File([await i.getType('image/png')], 'image.png', {type: 'image/png'}));
  if (!d.files.length) return;
  const offen = ziel.dispatchEvent(new ClipboardEvent('paste', {clipboardData: d, bubbles: true, cancelable: true, composed: true}));
  if (offen && ziel.isContentEditable) document.execCommand('insertImage', false, URL.createObjectURL(d.files[0]));
}, true);
