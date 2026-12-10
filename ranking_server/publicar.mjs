// Publica el servidor del ranking en Cloudflare y deja su dirección en data/ranking.json.
// Lo ejecuta PUBLICAR_RANKING.bat. Se puede volver a correr sin problema: reutiliza la base de datos.
import { execSync, spawnSync } from 'node:child_process';
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const toml = join(here, 'wrangler.toml');
const config = join(here, '..', 'data', 'ranking.json');
const run = (cmd) => execSync(cmd, { cwd: here, encoding: 'utf-8', stdio: ['inherit', 'pipe', 'pipe'] });

// 1. la base de datos (KV): se crea la primera vez y se reutiliza después
let id = existsSync(toml) ? (readFileSync(toml, 'utf-8').match(/id = "([0-9a-f]{32})"/) || [])[1] : null;
if (!id) {
  console.log('Creando la base de datos del ranking...');
  let out = '';
  try { out = run('npx --yes wrangler kv namespace create RANKING'); } catch (e) { out = String(e.stdout || '') + String(e.stderr || ''); }
  id = (out.match(/([0-9a-f]{32})/) || [])[1];
  if (!id) {   // ya existía de una vez anterior: la buscamos
    const list = JSON.parse(run('npx --yes wrangler kv namespace list'));
    const found = list.find((n) => /RANKING/.test(n.title));
    id = found && found.id;
  }
  if (!id) { console.error('No pude crear la base de datos. Revisa los mensajes de arriba.'); process.exit(1); }
}
writeFileSync(toml, `name = "incarry-ranking"
main = "worker.js"
compatibility_date = "2026-12-01"
workers_dev = true

[[kv_namespaces]]
binding = "RANKING"
id = "${id}"
`);

// 2. publicar el servidor. La primera vez Cloudflare pregunta si quieres un subdominio workers.dev:
//    esta publicación va con la ventana conectada para que puedas contestar "y" y escribir un nombre.
console.log('Publicando el servidor del ranking...');
console.log('Si pregunta "Would you like to register a workers.dev subdomain now?", escribe y, ENTER,');
console.log('y luego un nombre corto (por ejemplo: incarry).\n');
const first = spawnSync('npx --yes wrangler deploy', { cwd: here, shell: true, stdio: 'inherit' });
if (first.status !== 0) {
  console.error('\nNo se pudo publicar. Revisa los mensajes de arriba.');
  process.exit(1);
}

// 3. leer la dirección final: se vuelve a publicar (ya sin preguntas) para capturar el enlace
const second = spawnSync('npx --yes wrangler deploy', { cwd: here, shell: true, encoding: 'utf-8' });
const output = (second.stdout || '') + (second.stderr || '');
const url = (output.match(/https:\/\/[a-z0-9.-]+\.workers\.dev/) || [])[0];
if (!url) {
  console.error('\nSe publicó, pero no encontré la dirección. Cópiala de arriba (termina en .workers.dev)');
  console.error('y pégala en data/ranking.json así: {"url": "https://..."}');
  process.exit(1);
}
writeFileSync(config, JSON.stringify({ url }, null, 2) + '\n');
console.log(`\nListo. El ranking vive en ${url}`);
console.log('Quedó guardado en data/ranking.json. Ahora abre PUBLICAR_WEB.bat para generar el juego para itch.io.');
