#!/usr/bin/env python3
"""Prueba de humo del catálogo de Gelato Mix.

Uso:
    python3 tests/smoke_test.py            # corre las verificaciones
    python3 tests/smoke_test.py --shots    # además guarda capturas en tests/screenshots/

Levanta un servidor local sobre la raíz del proyecto, abre Chromium sin ventana
(Playwright) y revisa catálogo, buscador, carrito y mensaje de WhatsApp.
No abre WhatsApp de verdad: reemplaza window.open y lee la URL generada.
Sale con código 0 si todo pasa y 1 si algo falla.
"""
import functools
import http.server
import os
import socket
import sys
import threading
from urllib.parse import unquote

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WA = "https://wa.me/573017615114"
EXPECTED = {"Todos": 58, "Sin Azúcar": 13, "Tradicionales": 13}
SECTIONS = ["catalogo", "kits", "rentabilidad", "preparacion", "maquinas", "academia", "preguntas"]
GL_ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def serve(port):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=ROOT)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    shots = "--shots" in sys.argv
    results = []

    def check(name, ok, detail=""):
        results.append(ok)
        print(("OK    " if ok else "FALLA ") + name + (f"  [{detail}]" if detail else ""))

    port = free_port()
    httpd = serve(port)
    url = f"http://127.0.0.1:{port}/index.html"
    if shots:
        os.makedirs(os.path.join(ROOT, "tests", "screenshots"), exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=GL_ARGS)

        # ---------- escritorio ----------
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_load_state("load")
        page.wait_for_timeout(1500)
        page.evaluate("() => { localStorage.clear(); window.open = u => { window.__u = u; return {}; }; }")

        check("secciones clave presentes",
              all(page.locator(f"#{s}").count() == 1 for s in SECTIONS))

        counts = {}
        for cat in EXPECTED:
            page.click(f'.chip[data-cat="{cat}"]')
            page.wait_for_timeout(200)
            counts[cat] = page.locator("#productGrid .card").count()
        check("productos por línea", counts == EXPECTED, str(counts))
        page.click('.chip[data-cat="Todos"]')

        page.fill("#searchInput", "sin azucar fresa")
        page.wait_for_timeout(250)
        names = page.locator("#productGrid .card h3").all_inner_texts()
        check("buscador 'sin azucar fresa'", names == ["Fresa Sin Azúcar"], ", ".join(names))
        page.fill("#searchInput", "")
        page.wait_for_timeout(200)

        page.evaluate("() => { window.__u = null; document.getElementById('fabWa').click(); }")
        u = page.evaluate("() => window.__u")
        check("WhatsApp con carrito vacío abre chat en blanco", u == WA, str(u))

        page.evaluate("""() => {
            const i = n => PRODUCTS.findIndex(p => p.name === n);
            const ev = {clientX: 10, clientY: 10};
            addToCart(i('Vainilla'), ev); addToCart(i('Vainilla'), ev);
            addToCart(i('Lulo Premium'), ev); addToCart(i('Mora Sin Azúcar'), ev);
        }""")
        page.wait_for_timeout(300)
        check("contador del carrito", page.inner_text("#cartCount").strip() == "4",
              page.inner_text("#cartCount"))

        page.evaluate("() => { toggleCart(true); }")
        page.fill("#cName", "Prueba")
        page.fill("#cCity", "Cali")
        page.evaluate("() => { window.__u = null; sendToWhatsApp(); }")
        u = page.evaluate("() => window.__u") or ""
        msg = unquote(u.split("text=", 1)[1]) if "text=" in u else ""
        ok = (u.startswith(WA) and "equipo de Gelato Mix" in msg and "Lulo Premium" in msg
              and "Total estimado" in msg and "por cotizar" in msg and "Cali" in msg)
        check("mensaje de pedido por WhatsApp", ok, msg[:80].replace("\n", " ") + "…")
        if shots:
            page.screenshot(path=os.path.join(ROOT, "tests", "screenshots", "carrito.png"))
        page.evaluate("() => { clearCart(); toggleCart(false); localStorage.clear(); }")

        if shots:
            page.evaluate("() => scrollTo(0, 0)")
            page.wait_for_timeout(800)
            page.screenshot(path=os.path.join(ROOT, "tests", "screenshots", "escritorio.png"), timeout=90000)
        check("sin errores de JavaScript (escritorio)", not errors, "; ".join(errors)[:200])
        page.close()

        # ---------- celular ----------
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_load_state("load")
        page.wait_for_timeout(1500)
        overflow = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
        check("sin scroll horizontal en 390 px", overflow <= 1, f"sobra {overflow}px")
        if shots:
            page.screenshot(path=os.path.join(ROOT, "tests", "screenshots", "celular.png"), timeout=90000)
        check("sin errores de JavaScript (celular)", not errors, "; ".join(errors)[:200])
        page.close()
        browser.close()

    httpd.shutdown()
    passed = sum(results)
    print(f"\n{passed}/{len(results)} verificaciones pasaron")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
