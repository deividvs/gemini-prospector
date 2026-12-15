// Senha na frente de tudo (página e API). Usuário: qualquer; senha: env CRM_SENHA.
// Automação (MCP, n8n): header "Authorization: Bearer <CRM_TOKEN>".
import { next } from '@vercel/functions';
export const config = { matcher: '/(.*)' };
const iguais = (a, b) => {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0;
};
export default function middleware(request) {
  const senha = process.env.CRM_SENHA, token = process.env.CRM_TOKEN;
  if (!senha) return new Response('CRM_SENHA não configurada', { status: 503 });
  const auth = request.headers.get('authorization') || '';
  let ok = false;
  if (auth.startsWith('Basic ')) {
    try { const dec = atob(auth.slice(6)); ok = iguais(dec.slice(dec.indexOf(':') + 1), senha); } catch {}
  } else if (auth.startsWith('Bearer ') && token) {
    ok = iguais(auth.slice(7), token);
  }
  if (!ok) return new Response('Acesso restrito', { status: 401,
    headers: { 'WWW-Authenticate': 'Basic realm="Prospector CRM", charset="UTF-8"' } });
  return next();
}
