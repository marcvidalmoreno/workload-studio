// node tools/unpack.mjs
// One-off: splits the Claude "board" export (source/export.html) into editable files.
//   screens/<Name>.dc.html – the six screens' own markup (what you edit)
//   shared/                – runtime, React, React DOM, Inter font (same for every screen)
//   source/ids.json        – which asset ids map to which shared file (used by build.mjs)
// The export nests twice: the board bundles six pages, and each page bundles its assets + markup.
import fs from 'node:fs';
import zlib from 'node:zlib';
import { block, decode, SCREENS, SHARED, devResources } from './lib.mjs';

const outer = fs.readFileSync('source/export.html', 'utf8');
const manifest = JSON.parse(block(outer, 'manifest'));
const order = JSON.parse(block(outer, 'page_order'));

fs.mkdirSync('screens', { recursive: true });
fs.mkdirSync('shared', { recursive: true });
const ids = {};

order.forEach((pageId, i) => {
  const page = decode(manifest[pageId]).toString('utf8');
  const inner = JSON.parse(block(page, 'manifest'));
  const ext = JSON.parse(block(page, 'ext_resources')); // CDN url → asset id (React, React DOM)
  let html = JSON.parse(block(page, 'template'));

  for (const [id, entry] of Object.entries(inner)) {
    const data = decode(entry);
    const cdn = ext.find((e) => e.uuid === id)?.id;
    const name = cdn ? SHARED.byCdn[cdn] : SHARED.byMime[entry.mime];
    if (!name) throw new Error(`unknown asset ${id} ${entry.mime}`);
    if (!fs.existsSync(`shared/${name}`)) fs.writeFileSync(`shared/${name}`, data);
    ids[name] = ids[name] ?? { cdn, mime: entry.mime };
    html = html.split(id).join(`../shared/${name}`);
  }
  // React comes from the CDN unless window.__resources maps it: point it at shared/ while developing.
  html = html.replace(/<head[^>]*>/i, (m) => m + devResources());
  fs.writeFileSync(`screens/${SCREENS[i].file}`, html);
  console.log(SCREENS[i].file.padEnd(18), html.length);
});
fs.writeFileSync('source/ids.json', JSON.stringify(ids, null, 2) + '\n');
