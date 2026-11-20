import zlib from 'node:zlib';

// Board order = order in the export. `file` is the name the screens' own links use.
export const SCREENS = [
  { file: 'Main.dc.html', title: 'C · Run workspace · live run + queue', height: 1120 },
  { file: 'Run.dc.html', title: 'B · Bottleneck explainer · live What-if', height: 1260 },
  { file: 'Compare.dc.html', title: 'A · Decision-first comparator', height: 1100 },
  { file: 'Diff.dc.html', title: 'Compare 2 runs (diff)', height: 1260 },
  { file: 'Upload.dc.html', title: 'Checkpoint upload', height: 1240 },
  { file: 'Trace.dc.html', title: 'Trace timeline', height: 1320 },
];

export const SHARED = {
  byCdn: {
    'https://cdn.jsdelivr.net/npm/react@18.3.1/umd/react.production.min.js': 'react.production.min.js',
    'https://cdn.jsdelivr.net/npm/react-dom@18.3.1/umd/react-dom.production.min.js': 'react-dom.production.min.js',
  },
  byMime: { 'text/javascript': 'dc-runtime.js', 'font/woff2': 'inter.woff2' },
};

const DEV_START = '<!--dev-resources-->';
const DEV_END = '<!--/dev-resources-->';
export const devResources = () => {
  const map = Object.fromEntries(Object.entries(SHARED.byCdn).map(([cdn, f]) => [cdn, `../shared/${f}`]));
  return `${DEV_START}<script>window.__resources = ${JSON.stringify(map)};</script>${DEV_END}`;
};
export const stripDev = (html) => html.replace(new RegExp(`${DEV_START}[\\s\\S]*?${DEV_END}`, 'g'), '');

export function block(html, type) {
  const open = `<script type="__bundler/${type}">`;
  const a = html.indexOf(open);
  if (a < 0) throw new Error(`no __bundler/${type} block`);
  return html.slice(a + open.length, html.indexOf('</script>', a)).trim();
}
export function setBlock(html, type, value) {
  const open = `<script type="__bundler/${type}">`;
  const a = html.indexOf(open) + open.length;
  const b = html.indexOf('</script>', a);
  return html.slice(0, a) + '\n' + value + '\n  ' + html.slice(b);
}
export const decode = (entry) => {
  const buf = Buffer.from(entry.data, 'base64');
  return entry.compressed ? zlib.gunzipSync(buf) : buf;
};
export const encode = (text) => zlib.gzipSync(Buffer.from(text, 'utf8'), { level: 9 }).toString('base64');
// Same escaping the exporter uses for the template JSON, so "</script>" can't end the block early.
export const jsonForScript = (v) => JSON.stringify(v).replace(/<\//g, '<\\u002F');
