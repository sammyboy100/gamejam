// Servidor del ranking de InCarry (Cloudflare Workers + KV).
// GET  /ranking?dif=guerrero          -> {"top": [{"name": "...", "time": 312.4}, ...]}
// POST /ranking {"name","dif","time"} -> {"ok": true, "pos": 3, "top": [...]}
// Guarda los 50 mejores tiempos de cada dificultad en la base KV "RANKING".

const DIFS = ['aprendiz', 'guerrero', 'otorongo', 'leyenda'];
const KEEP = 50;
const SHOW = 10;
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
};

function reply(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', ...CORS },
  });
}

async function load(env, dif) {
  const text = await env.RANKING.get('top:' + dif);
  return text ? JSON.parse(text) : [];
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    if (url.pathname !== '/ranking') return reply({ error: 'no encontrado' }, 404);

    if (request.method === 'GET') {
      const dif = url.searchParams.get('dif');
      if (!DIFS.includes(dif)) return reply({ error: 'dificultad desconocida' }, 400);
      return reply({ top: (await load(env, dif)).slice(0, SHOW) });
    }

    if (request.method === 'POST') {
      let body;
      try { body = await request.json(); } catch { return reply({ error: 'json inválido' }, 400); }
      const dif = body.dif;
      const time = Number(body.time);
      let name = String(body.name || '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 14) || 'Anónimo';
      // la historia completa no se puede terminar en menos de un minuto ni dura más de 10 horas
      if (!DIFS.includes(dif) || !isFinite(time) || time < 60 || time > 36000) {
        return reply({ error: 'tiempo no válido' }, 400);
      }
      const rows = await load(env, dif);
      const entry = { name, time: Math.round(time * 10) / 10, date: new Date().toISOString().slice(0, 10) };
      rows.push(entry);
      rows.sort((a, b) => a.time - b.time);
      const kept = rows.slice(0, KEEP);
      await env.RANKING.put('top:' + dif, JSON.stringify(kept));
      const pos = kept.indexOf(entry) + 1;
      return reply({ ok: true, pos: pos || null, top: kept.slice(0, SHOW) });
    }
    return reply({ error: 'método no permitido' }, 405);
  },
};
