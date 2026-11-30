// Checks docs/marketplace-listing.md fields against Marketplace character limits.
import { readFileSync } from 'node:fs';

const md = readFileSync(new URL('./marketplace-listing.md', import.meta.url), 'utf8').replace(/\r/g, '');

const section = (title) => {
  const start = md.indexOf(`## ${title}`);
  if (start < 0) return '';
  const body = md.slice(md.indexOf('\n', start) + 1);
  const end = body.search(/\n## /);
  return (end < 0 ? body : body.slice(0, end)).trim();
};

const checks = [
  ['App name', section('App name'), 60],
  ['Tagline', section('Tagline'), 130],
  ['Summary', section('Summary'), 250],
  ['More details', section('More details'), 1000],
  ['Release summary', section('Release summary'), 80],
  ['Release notes', section('Release notes'), 1000],
];
const highlights = section('Highlights');
for (const m of highlights.matchAll(/### \d\. ([^\n]+)\n([^\n]+)/g)) {
  checks.push([`Highlight title: ${m[1]}`, m[1], 50], [`Highlight summary: ${m[1]}`, m[2], 220]);
}
for (const m of highlights.matchAll(/Caption: ([^\n]+)/g)) checks.push(['Caption', m[1], 220]);

let bad = 0;
for (const [name, text, max] of checks) {
  const n = [...text].length;
  const fail = !text || n > max;
  if (fail) bad++;
  console.log(`${fail ? 'FAIL' : 'ok  '} ${String(n).padStart(4)}/${max}  ${name}`);
}
process.exit(bad ? 1 : 0);
