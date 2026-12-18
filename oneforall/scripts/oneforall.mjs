// One local server for both types of composition. No package install or source checkout.
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import {spawn} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {serve, pageURL} from '../core/render/serve.mjs';

const root = fileURLToPath(new URL('../', import.meta.url));
const lib = path.resolve(root);
const [cmd, target, ...extra] = process.argv.slice(2);
const scripts = {render:'render', probe:'probe', stills:'stills', verify:'verify_promo', legible:'legible', events:'export_events'};
const usage = `node scripts/oneforall.mjs init DIR [--portrait] [--style SLUG]
node scripts/oneforall.mjs render DIR --out draft.mp4 [--fps 30 --shutter 180 --sfx mix.wav]
node scripts/oneforall.mjs stills DIR --times 0,0.5,1.5 --out sheet.png
node scripts/oneforall.mjs probe DIR [--fps 30]
node scripts/oneforall.mjs events DIR [--out events.json]
node scripts/oneforall.mjs verify DIR video.mp4 [--shots 0,1.5,3]
node scripts/oneforall.mjs legible DIR [--size 1920x1080 --cpu]
DIR may also be an HTML file. Remaining options go to the matching Python script.`;
function init(dir) {
  const opts = [...extra];
  const portrait = opts.includes('--portrait');
  const flags = opts.filter(x => x !== '--portrait');
  const style = flags[0] === '--style' && flags[1];
  if (flags.length && !(style && flags.length === 2)) throw Error(usage);
  if (style && (!/^[a-z0-9-]+$/.test(style) || !fs.existsSync(path.join(lib, 'styles', style, 'STYLE.md'))))
    throw Error('Unknown style. See styles/README.md.');
  const html = fs.readFileSync(path.join(lib,'templates','starter.html'),'utf8')
    .replace('/*SIZE*/1920, H=1080', portrait ? '1080, H=1920' : '1920, H=1080');
  const notes = ['# Treatment', '', style ? 'Style guide — styles/'+style+'/STYLE.md' : 'Choose a style or describe the product look.',
    'Frame — '+(portrait ? '1080 × 1920' : '1920 × 1080'), '', '## Brief and assets', '', '## Three visual concepts and the choice', '',
    '## Beats', '', '| Time | Action | What carries into the next shot | Audio | Reading window |', '|---|---|---|---|---|',''];
  fs.mkdirSync(dir, {recursive:true});
  if (fs.readdirSync(dir).length) throw Error('Choose a new or empty project directory.');
  fs.writeFileSync(path.join(dir,'index.html'), html, {flag:'wx'});
  fs.writeFileSync(path.join(dir,'TREATMENT.md'), notes.join('\n'), {flag:'wx'});
  console.log('Created',dir,'— replace the timing example with your own film.');
}
async function run() {
  if (!cmd || ['help','--help','-h'].includes(cmd)) return console.log(usage);
  if (!target || (cmd!=='init' && !Object.hasOwn(scripts,cmd))) throw Error(usage);
  const dst=path.resolve(target);
  if (cmd==='init') return init(dst);
  const entry=fs.statSync(dst).isDirectory()?path.join(dst,'index.html'):dst;
  if (!/\.html?$/i.test(entry) || !fs.statSync(entry).isFile()) throw Error('Expected an HTML composition.');
  if (cmd==='verify' && (!extra[0] || extra[0].startsWith('-'))) throw Error(usage);
  const venv=path.join(lib,'.venv',process.platform==='win32'?'Scripts/python.exe':'bin/python');
  const py=process.env.ONEFORALL_PYTHON || (fs.existsSync(venv)?venv:process.platform==='win32'?'python':'python3');
  const {server,port}=await serve(lib,0,entry);
  try {
    const url = new URL(pageURL(lib,port,path.dirname(entry)));
    url.pathname=url.pathname.replace(/index\.html$/,encodeURIComponent(path.basename(entry)));
    const args=cmd==='verify'?[extra[0],'--comp',url.href,...extra.slice(1)]:[url.href,...extra];
    const script=path.join(lib,'scripts',scripts[cmd]+'.py');
    const child=spawn(py,['-X','utf8',script,...args],{stdio:'inherit',env:{...process.env,PYTHONDONTWRITEBYTECODE:'1',PYTHONUTF8:'1'}});
    const stop=()=>child.kill();
    process.once('SIGINT',stop);
    process.once('SIGTERM',stop);
    process.exitCode=await new Promise((resolve,reject)=>{
      child.once('error',reject);
      child.once('exit',code=>resolve(code??1));
    });
  } finally { server.close(); server.closeAllConnections(); }
}
run().catch(e=>{console.error(e.message);process.exitCode=1;});
