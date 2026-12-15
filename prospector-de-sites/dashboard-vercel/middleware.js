// Tudo exige login, menos a tela de login. Automação: "Authorization: Bearer <CRM_TOKEN>".
import { next } from '@vercel/functions';
import { COOKIE, sessaoValida, lerCookie, iguais } from './lib/sessao.js';
export const config = { matcher: '/(.*)' };
const LIVRES = new Set(['/login', '/login.html', '/api/login', '/robots.txt', '/favicon.svg']);
export default async function middleware(request) {
  if (!process.env.CRM_SENHA) return new Response('CRM_SENHA não configurada', { status: 503 });
  const url = new URL(request.url);
  if (LIVRES.has(url.pathname)) return next();
  const auth = request.headers.get('authorization') || '';
  const token = process.env.CRM_TOKEN;
  if (auth.startsWith('Bearer ') && token && iguais(auth.slice(7), token)) return next();
  if (await sessaoValida(lerCookie(request, COOKIE))) return next();
  if (url.pathname.startsWith('/api/')) return Response.json({ erro: 'login necessário' }, { status: 401 });
  const destino = url.pathname === '/' ? '' : '?volta=' + encodeURIComponent(url.pathname + url.search);
  return Response.redirect(new URL('/login' + destino, url), 302);
}
