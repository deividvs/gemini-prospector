import { CAMPOS, ler, gravar, json, agora } from '../../lib/store.js';
const slugDe = request => decodeURIComponent(new URL(request.url).pathname.split('/').pop());
export async function PUT(request) {
  const slug = slugDe(request), ch = await request.json().catch(() => ({}));
  const sets = Object.keys(ch).filter(k => CAMPOS.includes(k) && k !== 'slug');
  if (sets.length) {
    const leads = await ler('leads', []), l = leads.find(x => x.slug === slug);
    if (l) { sets.forEach(k => { l[k] = ch[k] ?? null; }); l.atualizado = agora(); await gravar('leads', leads); }
  }
  return json({ ok: true });
}
export async function DELETE(request) {
  const slug = slugDe(request), leads = await ler('leads', []);
  const resto = leads.filter(x => x.slug !== slug);
  if (resto.length !== leads.length) await gravar('leads', resto);
  return json({ ok: true });
}
