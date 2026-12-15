// Dados em JSON no Vercel Blob PRIVADO. Leitura sempre sem cache.
import { put, get } from '@vercel/blob';
export const CAMPOS = ['slug','nome','nicho','cidade','nota','avaliacoes','email','telefone','whatsapp',
  'siteAntigo','motivo','status','urlNova','dataProposta','valor','obs',
  'contratoStatus','contratoEm','manutencao','pago','docCliente','endCliente'];
export async function ler(nome, padrao) {
  try {
    const r = await get(`crm/${nome}.json`, { access: 'private', useCache: false });
    if (!r || !r.stream) return padrao;
    return JSON.parse(await new Response(r.stream).text());
  } catch (e) {
    if (e && /not\s*found/i.test(e.name + e.message)) return padrao;
    throw e;
  }
}
export const gravar = (nome, dados) => put(`crm/${nome}.json`, JSON.stringify(dados), {
  access: 'private', addRandomSuffix: false, allowOverwrite: true, contentType: 'application/json' });
export const json = (obj, status = 200) => Response.json(obj, { status, headers: { 'Cache-Control': 'no-store' } });
export const agora = () => new Date().toLocaleString('sv-SE', { timeZone: 'America/Sao_Paulo' }).slice(0, 19);
