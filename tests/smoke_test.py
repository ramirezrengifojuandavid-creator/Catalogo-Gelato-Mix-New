#!/usr/bin/env python3
"""Prueba de humo del catálogo de Gelato Mix.

Uso:
    python3 tests/smoke_test.py           # verificaciones
    python3 tests/smoke_test.py --shots   # además guarda capturas en tests/screenshots/

Sale con 0 si todo pasa y con 1 si algo falla.
"""
import functools
import http.server
import os
import socketserver
import sys
import threading
from urllib.parse import unquote

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, 'tests', 'screenshots')
CHROME = '/opt/pw-browsers/chromium'  # navegador del entorno en la nube

# Valores esperados: actualízalos si cambian los productos a propósito.
TOTAL_PRODUCTS = 58
LINE_COUNTS = {'Tradicionales': 13, 'Sin Azúcar': 13}
SECTIONS = ['#catalogo', '#kits', '#rentabilidad', '#preparacion', '#maquinas',
            '#ruta', '#academia', '#preguntas']
WA = 'https://wa.me/573017615114'

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('  OK   ' if ok else '  FALLA') + f' {name}' + (f' — {detail}' if detail and not ok else ''))


def serve():
    handler = functools.partial(QuietHandler, directory=ROOT)
    httpd = socketserver.TCPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def launch(p):
    args = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
    try:
        return p.chromium.launch(args=args)
    except Exception:
        return p.chromium.launch(executable_path=CHROME, args=args)


# Reemplaza window.open para leer la URL de WhatsApp sin abrirla.
SPY = "window.__opened = []; window.open = (u) => { window.__opened.push(u); return {}; };"


def main():
    shots = '--shots' in sys.argv
    if shots:
        os.makedirs(SHOTS, exist_ok=True)
    httpd = serve()
    url = f'http://127.0.0.1:{httpd.server_address[1]}/index.html'

    with sync_playwright() as p:
        browser = launch(p)

        # ---------- Escritorio ----------
        ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
        ctx.add_init_script(SPY)
        page = ctx.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(url, wait_until='load')
        page.wait_for_timeout(2500)

        check('1. Carga sin errores de JavaScript', not errors, '; '.join(errors[:3]))

        missing = [s for s in SECTIONS if not page.query_selector(s)]
        check('2. Secciones clave presentes', not missing, 'faltan ' + ', '.join(missing))

        n = page.evaluate('PRODUCTS.length')
        counts = page.evaluate('PRODUCTS.reduce((o,p)=>(o[p.cat]=(o[p.cat]||0)+1,o),{})')
        bad = {k: counts.get(k) for k, v in LINE_COUNTS.items() if counts.get(k) != v}
        check(f'3. {TOTAL_PRODUCTS} productos y conteo por línea', n == TOTAL_PRODUCTS and not bad,
              f'productos={n}, diferencias={bad}')

        page.fill('#searchInput', 'sin azucar fresa')
        page.wait_for_timeout(500)
        names = page.eval_on_selector_all('#productGrid .card h3', 'els => els.map(e => e.textContent.trim())')
        check('4. Buscador por palabras', 'Fresa Sin Azúcar' in names, f'resultados={names[:5]}')
        page.evaluate('clearFilters()')

        page.evaluate('localStorage.clear(); cart = {}; renderCart();')
        page.click('#fabWa')
        opened = page.evaluate('window.__opened')
        check('5. WhatsApp flotante con carrito vacío', opened and opened[-1] == WA, f'abrió {opened}')

        page.evaluate("""() => {
            const i = PRODUCTS.findIndex(p => p.name === 'Vainilla' && p.cat === 'Tradicionales');
            const j = PRODUCTS.findIndex(p => p.cat === 'Sin Azúcar');
            addToCart(i); addToCart(i); addToCart(j);
        }""")
        badge = page.text_content('#cartCount').strip()
        check('6. Contador del carrito', badge == '3', f'contador={badge}')

        page.evaluate("toggleCart(true)")
        page.wait_for_timeout(400)
        page.fill('#cCity', 'Cali')
        page.evaluate('sendToWhatsApp()')
        opened = page.evaluate('window.__opened')
        msg = unquote(opened[-1]) if opened else ''
        need = ['equipo de Gelato Mix', 'Vainilla', 'Total estimado', 'por cotizar', 'Cali']
        miss = [w for w in need if w not in msg]
        check('7. Mensaje de pedido por WhatsApp', msg.startswith(WA) and not miss, f'falta {miss}')
        if shots:
            page.screenshot(path=os.path.join(SHOTS, 'carrito-1440.png'))
        page.evaluate('toggleCart(false); clearCart();')

        txt = page.text_content('#maquinas') or ''
        check('8. Máquinas: llegada en enero', 'enero' in txt.lower(), 'no menciona enero')

        if shots:
            page.evaluate('window.scrollTo(0,0)')
            page.wait_for_timeout(600)
            page.screenshot(path=os.path.join(SHOTS, 'inicio-1440.png'))
            page.screenshot(path=os.path.join(SHOTS, 'completo-1440.png'), full_page=True)
        ctx.close()

        # ---------- Celular ----------
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        merr = []
        page.on('pageerror', lambda e: merr.append(str(e)))
        page.goto(url, wait_until='load')
        page.wait_for_timeout(2000)
        page.evaluate("""async () => { for(let y=0; y<document.body.scrollHeight; y+=700){ scrollTo(0,y); await new Promise(r=>setTimeout(r,60)); } }""")
        page.wait_for_timeout(500)
        sw = page.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
        check('9. Sin scroll horizontal en 390 px (y sin errores)', sw[0] <= sw[1] and not merr,
              f'ancho={sw}, errores={merr[:2]}')
        if shots:
            page.evaluate('window.scrollTo(0,0)')
            page.wait_for_timeout(600)
            page.screenshot(path=os.path.join(SHOTS, 'inicio-390.png'))
            page.screenshot(path=os.path.join(SHOTS, 'completo-390.png'), full_page=True)
        ctx.close()
        browser.close()

    httpd.shutdown()
    failed = [r for r in results if not r[1]]
    print(f'\n{len(results) - len(failed)}/{len(results)} verificaciones correctas.')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
