import { ler, gravar, json } from '../lib/store.js';
// Na nuvem a senha da hospedagem NUNCA é guardada: o campo "senha" é ignorado.
const soTexto = o => Object.fromEntries(Object.entries(o || {}).filter(([k, v]) => typeof v === 'string' && k !== 'senha'));
export async function GET() {
  const c = await ler('config', {});
  return json({ contratante: c.contratante || {}, hostgator: { ...(c.hostgator || {}), senhaDefinida: false } });
}
export async function PUT(request) {
  const corpo = await request.json().catch(() => ({})), c = await ler('config', {});
  if ('contratante' in corpo || 'hostgator' in corpo) {
    if (corpo.contratante) c.contratante = { ...(c.contratante || {}), ...soTexto(corpo.contratante) };
    if (corpo.hostgator) c.hostgator = { ...(c.hostgator || {}), ...soTexto(corpo.hostgator) };
  } else c.contratante = { ...(c.contratante || {}), ...soTexto(corpo) };
  await gravar('config', c);
  return json({ ok: true });
}
