import { criarSessao, cookieSessao, iguais, DURACAO } from '../lib/sessao.js';
const espera = ms => new Promise(r => setTimeout(r, ms));
export async function POST(request) {
  const { usuario = '', senha = '' } = await request.json().catch(() => ({}));
  const userOk = iguais(String(usuario).trim().toLowerCase(), (process.env.CRM_USUARIO || '').toLowerCase());
  const senhaOk = iguais(String(senha), process.env.CRM_SENHA || '');
  if (!process.env.CRM_SENHA || !process.env.CRM_USUARIO || !userOk || !senhaOk) {
    await espera(700); // freia tentativa em massa
    return Response.json({ erro: 'Usuário ou senha incorretos.' }, { status: 401 });
  }
  return Response.json({ ok: true }, { headers: { 'Set-Cookie': cookieSessao(await criarSessao(), DURACAO), 'Cache-Control': 'no-store' } });
}
