import { sql, CAMPOS, EXTRAS, json, erro } from '../../lib/db.js';
const slugDe = request => decodeURIComponent(new URL(request.url).pathname.split('/').pop());
export async function PUT(request) {
  const ch = await request.json().catch(() => ({}));
  const sets = Object.keys(ch).filter(k => CAMPOS.includes(k) || EXTRAS.includes(k));
  try {
    if (sets.length) {
      const row = Object.fromEntries(sets.map(k => [k, ch[k] ?? null]));
      await sql`update crm.leads set ${sql(row, sets)} where slug = ${slugDe(request)}`;
    }
    return json({ ok: true });
  } catch (e) { return erro(e); }
}
export async function DELETE(request) {
  try { await sql`delete from crm.leads where slug = ${slugDe(request)}`; return json({ ok: true }); }
  catch (e) { return erro(e); }
}
