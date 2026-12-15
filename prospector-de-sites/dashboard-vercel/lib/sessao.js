// Sessão assinada (HMAC-SHA256) em cookie HttpOnly. Trocar a senha derruba todas as sessões.
export const COOKIE = 'crm_sessao';
export const DURACAO = 60 * 60 * 24 * 30; // 30 dias
const enc = new TextEncoder();
const b64u = buf => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const chave = () => crypto.subtle.importKey('raw', enc.encode('crm|' + (process.env.CRM_USUARIO || '') + '|' + process.env.CRM_SENHA),
  { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
const assinar = async txt => b64u(await crypto.subtle.sign('HMAC', await chave(), enc.encode(txt)));
export const iguais = (a, b) => {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0;
};
export async function criarSessao() {
  const corpo = b64u(enc.encode(JSON.stringify({ exp: Math.floor(Date.now() / 1000) + DURACAO })));
  return corpo + '.' + await assinar(corpo);
}
export async function sessaoValida(token) {
  if (!token || !process.env.CRM_SENHA) return false;
  const [corpo, sig] = token.split('.');
  if (!corpo || !sig || !iguais(sig, await assinar(corpo))) return false;
  try {
    const { exp } = JSON.parse(atob(corpo.replace(/-/g, '+').replace(/_/g, '/')));
    return exp > Date.now() / 1000;
  } catch { return false; }
}
export const lerCookie = (request, nome) => {
  const m = (request.headers.get('cookie') || '').match(new RegExp('(?:^|;\\s*)' + nome + '=([^;]+)'));
  return m ? decodeURIComponent(m[1]) : null;
};
export const cookieSessao = (valor, maxAge) =>
  `${COOKIE}=${valor}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAge}`;
