// node tools/build.mjs [--copy]
// Repacks screens/*.dc.html into one self-contained file: dist/workload-studio-prototype.html.
// It reuses source/export.html (the original export plus the local router and fit-to-width
// script) and only swaps each screen's markup, so the loader and the shared assets stay as exported.
// --copy also writes it into the resume repo's imec prep folder (path in RESUME_PREP below).
import fs from 'node:fs';
import path from 'node:path';
import { block, setBlock, decode, encode, jsonForScript, stripDev, SCREENS } from './lib.mjs';

const RESUME_PREP = process.env.RESUME_PREP || '../resume/offers/2026-11-05-ai-inference-frontend-ux-freelance-leuven/prep/workload-studio-prototype.html';

let outer = fs.readFileSync('source/export.html', 'utf8');
const manifest = JSON.parse(block(outer, 'manifest'));
const order = JSON.parse(block(outer, 'page_order'));

order.forEach((pageId, i) => {
  let page = decode(manifest[pageId]).toString('utf8');
  const inner = JSON.parse(block(page, 'manifest'));
  const ext = JSON.parse(block(page, 'ext_resources'));
  const ids = JSON.parse(fs.readFileSync('source/ids.json', 'utf8'));
  let html = stripDev(fs.readFileSync(`screens/${SCREENS[i].file}`, 'utf8'));
  // shared/<name> back to this page's own asset id
  for (const [id, entry] of Object.entries(inner)) {
    const cdn = ext.find((e) => e.uuid === id)?.id;
    const name = Object.keys(ids).find((n) => (cdn ? ids[n].cdn === cdn : !ids[n].cdn && ids[n].mime === entry.mime));
    html = html.split(`../shared/${name}`).join(id);
  }
  if (html.includes('../shared/')) throw new Error(`${SCREENS[i].file}: unknown ../shared/ reference`);
  page = setBlock(page, 'template', jsonForScript(html));
  manifest[pageId] = { ...manifest[pageId], data: encode(page), compressed: true };
});

outer = setBlock(outer, 'manifest', JSON.stringify(manifest));
fs.mkdirSync('dist', { recursive: true });
fs.writeFileSync('dist/workload-studio-prototype.html', outer);
console.log('dist/workload-studio-prototype.html', Math.round(outer.length / 1024), 'KB');
if (process.argv.includes('--copy')) {
  fs.writeFileSync(RESUME_PREP, outer);
  console.log('copied to', RESUME_PREP);
  // The guide too: its screen links point at the one-file prototype, screenshots go in a folder next to it.
  const prep = path.dirname(RESUME_PREP);
  const guide = fs.readFileSync('guide.html', 'utf8')
    .replace(/href="screens\/[A-Za-z]+\.dc\.html"/g, 'href="workload-studio-prototype.html" target="_blank" rel="noopener"')
    .replace(/href="board\.html"/g, 'href="workload-studio-prototype.html" target="_blank" rel="noopener"')
    .replace(/src="guide\//g, 'src="workload-studio-guide/')
    .replace(/href="about\.html"/g, 'href="https://ai-workload-benchmarking-concept.vercel.app/about"');
  fs.writeFileSync(path.join(prep, 'workload-studio-guide.html'), guide);
  fs.mkdirSync(path.join(prep, 'workload-studio-guide'), { recursive: true });
  for (const f of fs.readdirSync('guide')) fs.copyFileSync(path.join('guide', f), path.join(prep, 'workload-studio-guide', f));
  console.log('guide copied to', path.join(prep, 'workload-studio-guide.html'));
}
