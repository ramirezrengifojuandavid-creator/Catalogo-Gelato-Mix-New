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
LINE_COUNTS = {'Tradicionales': 13, 'Premium': 13, 'Sin Azúcar': 13, 'Limpieza': 4}
SECTIONS = ['#inicio', '#mezclas', '#promo', '#diferencias', '#catalogo', '#kits', '#insumos', '#rentabilidad',
            '#academia', '#preparacion', '#preguntas', '#instagram', '#contacto']
NAV = ['Inicio', 'Mezclas', 'Sabores', 'Promoción 20 + 1', 'Calculadora', 'Kits', 'Aprende', 'Contacto']
PROMO_CASES = {0: 0, 5: 0, 15: 0, 19: 0, 20: 1, 21: 1, 39: 1, 40: 2, 41: 2, 60: 3}
WA = 'https://wa.me/573017615114'

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('  OK   ' if ok else '  FALLA') + f' {name}' + (f' — {detail}' if detail and not ok else ''))


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    httpd = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=ROOT))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def launch(p):
    args = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
    try:
        return p.chromium.launch(args=args)
    except Exception:
        return p.chromium.launch(executable_path=CHROME, args=args)


# Reemplaza window.open para leer la URL de WhatsApp sin abrirla.
SPY = "window.__opened = []; window.open = (u) => { window.__opened.push(u); return {}; };"

# Pone n bolsas de una línea en el carrito (repartidas entre sabores) usando las funciones del sitio.
FILL = """([cat, n]) => { const ids = PRODUCTS.map((p, i) => i).filter(i => PRODUCTS[i].cat === cat);
  for(let k = 0; k < n; k++) addToCart(ids[k % ids.length]); }"""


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

        order = page.evaluate(f"{SECTIONS}.map(s => document.querySelector(s)).map(el => el ? el.getBoundingClientRect().top + scrollY : -1)")
        ok = all(v >= 0 for v in order) and order == sorted(order)
        check('2. Secciones en el orden pedido', ok, f'posiciones={order}')

        nav = page.eval_on_selector_all('#navLinks a:not([hidden])', 'els => els.map(e => e.textContent.trim())')
        maq = page.evaluate("[document.getElementById('maquinas').hidden, getComputedStyle(document.getElementById('maquinas')).display]")
        check('3. Menú nuevo y máquinas ocultas (sin borrar)', nav == NAV and maq[0] and maq[1] == 'none', f'menú={nav}, máquinas={maq}')

        n = page.evaluate('PRODUCTS.length')
        counts = page.evaluate('PRODUCTS.reduce((o,p)=>(o[p.cat]=(o[p.cat]||0)+1,o),{})')
        bad = {k: counts.get(k) for k, v in LINE_COUNTS.items() if counts.get(k) != v}
        check(f'4. {TOTAL_PRODUCTS} productos y conteo por línea', n == TOTAL_PRODUCTS and not bad, f'productos={n}, diferencias={bad}')

        page.fill('#searchInput', 'sin azucar fresa')
        page.wait_for_timeout(400)
        names = page.eval_on_selector_all('#productGrid .card h3', 'els => els.map(e => e.textContent.trim())')
        page.evaluate('clearFilters()')
        page.click('#catGrid .cat[data-cat="Premium"]')
        page.wait_for_timeout(500)
        prem = page.eval_on_selector_all('#productGrid .card', 'els => els.length')
        page.evaluate("setCategory('Todos')")
        check('5. Buscador y filtro por línea', 'Fresa Sin Azúcar' in names and prem == 13, f'búsqueda={names[:3]}, premium={prem}')

        page.evaluate('localStorage.clear(); cart = {}; renderCart();')
        page.click('#fabWa')
        opened = page.evaluate('window.__opened')
        check('6. WhatsApp flotante con carrito vacío', opened and opened[-1] == WA, f'abrió {opened}')

        # ---------- Promoción 20 + 1 ----------
        got = page.evaluate(f"{list(PROMO_CASES)}.map(n => promoGifts(n))")
        exp = list(PROMO_CASES.values())
        miss = page.evaluate('[promoState(5).missing, promoState(15).missing, promoState(20).missing]')
        check('7. Matemática 20 + 1 (0,5,15,19,20,21,39,40,41,60)', got == exp and miss == [15, 5, 20], f'obtenido={got}, faltan={miss}')

        res = {}
        for label, plan in {
            '19 Trad': [('Tradicionales', 19)],
            '19 Trad + limpieza, yogurt, vending': [('Tradicionales', 19), ('Limpieza', 3), ('Yogurt', 2), ('Vending', 2), ('Sin Azúcar', 2)],
            '19 Trad + 1 Premium': [('Tradicionales', 19), ('Premium', 1)],
            '39 mixtas': [('Tradicionales', 20), ('Premium', 19)],
            '40 mixtas': [('Tradicionales', 20), ('Premium', 20)],
            '41 mixtas': [('Tradicionales', 21), ('Premium', 20)],
        }.items():
            page.evaluate('cart = {}; renderCart();')
            for cat, k in plan:
                page.evaluate(FILL, [cat, k])
            res[label] = page.evaluate('cartTotals().promo.gifts')
        exp = {'19 Trad': 0, '19 Trad + limpieza, yogurt, vending': 0, '19 Trad + 1 Premium': 1, '39 mixtas': 1, '40 mixtas': 2, '41 mixtas': 2}
        check('8. Solo cuentan Tradicional y Premium (no limpieza ni otras)', res == exp, f'{res}')

        # Las bolsas de regalo no se cobran ni cuentan para más regalos
        page.evaluate('cart = {}; renderCart();')
        page.evaluate(FILL, ['Tradicionales', 20])
        t = page.evaluate('[cartTotals().total, cartTotals().qty, cartTotals().promo.eligible]')
        exp_total = page.evaluate("PRODUCTS.filter(p=>p.cat==='Tradicionales').reduce((s,p,k,a)=>s,0)")
        manual = page.evaluate("""() => { const ids = PRODUCTS.map((p,i)=>i).filter(i=>PRODUCTS[i].cat==='Tradicionales'); let s=0; for(let k=0;k<20;k++) s+=PRODUCTS[ids[k%ids.length]].price; return s; }""")
        check('9. El regalo no se cobra ni genera más regalos', t == [manual, 20, 20], f'total/unidades/elegibles={t}, esperado total={manual}')

        # ---------- Arma tu caja ----------
        page.evaluate("cart = {}; renderCart(); box = {}; saveBox(); renderBoxGrid(); renderBoxSummary();")
        page.click('[data-start="personal"]')
        page.wait_for_timeout(300)
        page.evaluate("""() => {
          const T = n => PRODUCTS.findIndex(p => p.cat === 'Tradicionales' && p.name === n);
          const P = n => PRODUCTS.findIndex(p => p.cat === 'Premium' && p.name === n);
          boxStep(T('Vainilla'), 1); boxStep(T('Vainilla'), 1); boxStep(T('Chocolate'), 1); boxStep(T('Limón'), 1);
          document.querySelector('#bTabs [data-tab=Premium]').click();
          boxStep(P('Chocolate Premium'), 1); boxStep(P('Fresa Premium'), 1); boxStep(P('Fresa Premium'), 1); boxStep(P('Fresa Premium'), -1);
          document.querySelector('#bTabs [data-tab=Tradicionales]').click();
          boxStep(T('Limón'), 1); boxRemove(T('Limón'));
        }""")
        bt = page.evaluate('[boxTotals().bags, boxTotals().sub, document.querySelectorAll("#bSum .bs-row").length]')
        exp_sub = 2 * 21000 + 30000 + 38000 + 29000
        check('10. Caja: sabores de ambas líneas, precios por sabor, quitar y subtotal', bt == [5, exp_sub, 4], f'bolsas/subtotal/filas={bt}, esperado subtotal={exp_sub}')

        page.click('#boxAdd')
        page.wait_for_timeout(400)
        lines = page.evaluate("Object.values(cart).map(x => x.name + '×' + x.qty).sort()")
        empty_box = page.evaluate('boxTotals().bags')
        check('11. La caja pasa al carrito con cada referencia', lines == sorted(['Vainilla×2', 'Chocolate×1', 'Chocolate Premium×1', 'Fresa Premium×1']) and empty_box == 0, f'{lines}, caja={empty_box}')
        page.evaluate('toggleCart(false)')

        # ---------- Persistencia y protección del carrito ----------
        page.evaluate("""() => { const c = JSON.parse(localStorage.getItem('gm_cart'));
          const k = Object.keys(c), v = k.find(x => x.startsWith('Vainilla|')), ch = k.find(x => x.startsWith('Chocolate|'));
          c[v].price = 1; c[v].qty = 2.7; c[ch].qty = -4; c['Falso|1 kg'] = {name:'Falso', price:1, qty:50};
          localStorage.setItem('gm_cart', JSON.stringify(c)); }""")
        page.reload(wait_until='load')
        page.wait_for_timeout(1500)
        kept = page.evaluate("(() => { const v = Object.values(cart).find(x => x.name === 'Vainilla'); return [Object.values(cart).map(x => x.name).sort(), v && v.price, v && v.qty]; })()")
        check('12. El carrito se conserva y se valida al recargar', kept[0] == sorted(['Vainilla', 'Chocolate Premium', 'Fresa Premium']) and kept[1] == 21000 and kept[2] == 2, f'{kept}')

        # ---------- Mensaje de WhatsApp ----------
        page.evaluate('cart = {}; renderCart();')
        page.evaluate(FILL, ['Tradicionales', 15])
        page.evaluate(FILL, ['Premium', 6])
        page.evaluate("addToCart(PRODUCTS.findIndex(p => p.name === 'Sanitizante')); addToCart(PRODUCTS.findIndex(p => p.cat === 'Sin Azúcar'));")
        page.evaluate('toggleCart(true)')
        page.wait_for_timeout(400)
        page.fill('#cName', 'Cliente de prueba')
        page.fill('#cCity', 'Cali')
        page.fill('#cObs', 'Entregar en la mañana')
        page.evaluate('sendToWhatsApp()')
        opened = page.evaluate('window.__opened')
        msg = unquote(opened[-1]) if opened else ''
        need = ['equipo de Gelato Mix', '*Cliente*', 'Nombre: Cliente de prueba', 'Ciudad de entrega: Cali', 'Vainilla* · Tradicional · 1000\u00a0g',
                '· Premium · 1000\u00a0g', '2 × $21.000 = $42.000', 'Bolsas que cuentan: 21', 'Bolsas adicionales de regalo: 1 (sin costo)',
                'Total estimado', 'Sin Azúcar por cotizar', 'Envío: por cotizar a Cali', 'Entregar en la mañana']
        miss = [w for w in need if w not in msg]
        gift_line = next((l for l in msg.split('\n') if 'regalo' in l), '')
        check('13. Mensaje de WhatsApp completo', msg.startswith(WA) and not miss, f'falta {miss}')
        check('14. El regalo no revela su referencia interna', gift_line and 'Tradicional' not in gift_line, gift_line)
        if shots:
            page.screenshot(path=os.path.join(SHOTS, 'carrito-1440.png'))
        page.evaluate('toggleCart(false)')

        # ---------- Ficha y calculadora ----------
        page.evaluate("openQuick(PRODUCTS.findIndex(p => p.name === 'Vainilla Premium'))")
        page.wait_for_timeout(400)
        qv = page.evaluate("[!!document.querySelector('#qvInfo .qv-promo'), document.querySelectorAll('#qvInfo .qv-rel button').length, !!document.querySelector('#qvInfo .qv-desc')]")
        page.evaluate('closeQuick()')
        check('15. Ficha con descripción, promoción y relacionadas', qv[0] and qv[1] > 0 and qv[2], f'{qv}')

        page.select_option('#calcProd', str(page.evaluate("PRODUCTS.findIndex(p => p.name === 'Chocolate Premium')")))
        page.wait_for_timeout(200)
        c1 = page.evaluate("[calc.rinde, document.getElementById('tileMezcla').textContent, document.querySelector('#calcHero .val').textContent]")
        page.fill('#calcFijos', '1000000')
        page.wait_for_timeout(200)
        neta2 = page.evaluate('calcMath().neta')
        neta1 = page.evaluate('calc.fijos = 0; calcMath().neta')
        check('16. Calculadora: rendimiento, mezcla por cono y gastos fijos', c1[0] == 50 and c1[1] == '$760' and neta1 - neta2 == 1000000 and 'NaN' not in c1[2], f'{c1}, diferencia={neta1 - neta2}')
        page.evaluate('cart = {}; renderCart();')

        # ---------- Insumos, Instagram y datos del negocio ----------
        page.click('#insKit .btn')
        page.wait_for_timeout(300)
        kit = page.evaluate("Object.values(cart).map(x => x.name).sort()")
        page.evaluate('toggleCart(false); cart = {}; renderCart();')
        html = page.content()
        ig = page.get_attribute('#instagram .ig-follow', 'href')
        bad = [w for w in ['leche fría', 'local 1146', '¿Cuándo llegan las máquinas'] if w in html]
        ok = kit == sorted(['Jabón Líquido Neutro Biodegradable', 'Sanitizante', 'Vaselina para Alimentos']) and 'local 1134' in html and not bad
        check('17. Kit de limpieza, leche líquida entera y local 1134', ok, f'kit={kit}, sobra={bad}')

        # Instagram: sin enlaces muestra temas al perfil; con enlaces solo acepta URLs reales de Instagram
        prof = 'https://www.instagram.com/gelato.mix.distribuidora/'
        empty = page.evaluate("[...document.querySelectorAll('#igGallery a')].map(a => a.href)")
        foot = page.evaluate(f"!!document.querySelector('footer a[href=\"{prof}\"]')")
        got = page.evaluate("""() => { const old = INSTAGRAM.posts;
          INSTAGRAM.posts = [{url:'https://www.instagram.com/reel/ABC123/?igsh=x', title:'Preparación'}, {url:'https://www.instagram.com/p/XYZ_9/', img:'media/ig/a.jpg'},
            {url:'https://evil.example.com/reel/1/'}, {url:'javascript:alert(1)'}, {url:'https://www.instagram.com/reel/Q/', img:'https://otro.com/x.jpg', title:'<b>x</b>'}];
          renderInstagram();
          const r = {full:[...document.querySelectorAll('#igGallery a')].map(a => [a.getAttribute('href'), a.target, a.rel]),
            mini: document.querySelectorAll('#igMini .igp').length, imgs:[...document.querySelectorAll('#igGallery img')].map(i => [i.getAttribute('src'), i.loading]),
            raw: document.getElementById('igGallery').innerHTML.includes('<b>x</b>')};
          INSTAGRAM.posts = old; renderInstagram(); return r; }""")
        exp = [['https://www.instagram.com/reel/ABC123/', '_blank', 'noopener'], ['https://www.instagram.com/p/XYZ_9/', '_blank', 'noopener'], ['https://www.instagram.com/reel/Q/', '_blank', 'noopener']]
        ok = ig == prof and foot and len(empty) == 4 and all(u == prof for u in empty) and got['full'] == exp and got['mini'] == 3 and got['imgs'] == [['media/ig/a.jpg', 'lazy']] and not got['raw']
        check('18. Instagram: perfil, galería configurable, enlaces válidos y carga diferida', ok, f'{got}, vacío={empty}, pie={foot}')

        if shots:
            page.evaluate('window.scrollTo(0,0)')
            page.wait_for_timeout(600)
            page.screenshot(path=os.path.join(SHOTS, 'inicio-1440.png'))
            page.screenshot(path=os.path.join(SHOTS, 'completo-1440.png'), full_page=True)
        ctx.close()

        # ---------- Celular ----------
        def phone(mobile):
            c = browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=mobile, has_touch=True)
            c.add_init_script(SPY)
            pg = c.new_page()
            err = []
            pg.on('pageerror', lambda e: err.append(str(e)))
            pg.goto(url, wait_until='load')
            pg.wait_for_timeout(2000)
            pg.evaluate(FILL, ['Tradicionales', 21])
            pg.evaluate("""async () => { for(let y = 0; y < document.body.scrollHeight; y += 700){ scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); } }""")
            pg.wait_for_timeout(400)
            return c, pg, err, pg.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')

        c, pg, merr, sw = phone(False)
        c2, pg2, merr2, sw2 = phone(True)
        ok = sw == [390, 390] and sw2[1] == 390 and not merr and not merr2
        check('19. Sin scroll horizontal en 390 px (y sin errores)', ok, f'ancho={sw} / modo celular={sw2}, errores={(merr + merr2)[:2]}')
        if shots:
            pg2.evaluate('window.scrollTo(0,0)')
            pg2.wait_for_timeout(600)
            pg2.screenshot(path=os.path.join(SHOTS, 'inicio-390.png'))
            pg2.screenshot(path=os.path.join(SHOTS, 'completo-390.png'), full_page=True)
        c.close()
        c2.close()
        browser.close()

    httpd.shutdown()
    failed = [r for r in results if not r[1]]
    print(f'\n{len(results) - len(failed)}/{len(results)} verificaciones correctas.')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
