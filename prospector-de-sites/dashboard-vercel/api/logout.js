import { cookieSessao } from '../lib/sessao.js';
export function GET(request) {
  return new Response(null, { status: 302, headers: {
    'Set-Cookie': cookieSessao('', 0), Location: new URL('/login', request.url).toString() } });
}
