import { CAMPOS, ler, gravar, json, agora } from '../../lib/store.js';
export async function GET() { return json(await ler('leads', [])); }
export async function POST(request) {
  const l = await request.json().catch(() => null);
  if (!l || !l.slug) return json({ erro: 'slug obrigatório' }, 400);
  const novo = Object.fromEntries(CAMPOS.map(k => [k, l[k] ?? null]));
  novo.atualizado = agora();
  const leads = (await ler('leads', [])).filter(x => x.slug !== l.slug);
  leads.push(novo); await gravar('leads', leads);
  return json({ ok: true });
}
