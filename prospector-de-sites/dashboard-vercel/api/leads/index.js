import { sql, CAMPOS, EXTRAS, json, erro } from '../../lib/db.js';
export async function GET() {
  try {
    const rows = await sql`
      select slug, nome, nicho, cidade, bairro, endereco, nota::float8 as nota, avaliacoes, email, telefone,
             whatsapp, "siteAntigo", motivo, status, "urlNova", "dataProposta", valor::float8 as valor, obs,
             "contratoStatus", "contratoEm", manutencao::float8 as manutencao, pago, "docCliente", "endCliente",
             place_id, maps_url, origem, to_char(atualizado at time zone 'America/Sao_Paulo', 'YYYY-MM-DD HH24:MI') as atualizado
      from crm.leads order by criado`;
    return json(rows);
  } catch (e) { return erro(e); }
}
// Cria ou substitui um lead pelo slug (painel e automação).
export async function POST(request) {
  const l = await request.json().catch(() => null);
  if (!l || !l.slug) return json({ erro: 'slug obrigatório' }, 400);
  const cols = ['slug', ...CAMPOS, ...EXTRAS].filter(k => k === 'slug' || k in l);
  const row = Object.fromEntries(cols.map(k => [k, l[k] ?? null]));
  const upd = cols.filter(k => k !== 'slug');
  try {
    if (upd.length) await sql`insert into crm.leads ${sql(row, cols)}
      on conflict (slug) do update set ${sql(row, upd)}`;
    else await sql`insert into crm.leads (slug) values (${l.slug}) on conflict (slug) do nothing`;
    return json({ ok: true });
  } catch (e) { return erro(e); }
}
