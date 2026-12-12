---
name: browser-testing
description: Pruebas automáticas en navegador real (Playwright con Chromium) para el catálogo de Gelato Mix. Úsala después de cualquier cambio en index.html, antes de entregar o publicar, al verificar el carrito, los filtros, el buscador, el mensaje de WhatsApp, la vista rápida, las animaciones 3D o el diseño en celular y escritorio, o cuando haya que tomar capturas o leer errores de consola. Palabras clave — probar, test, QA, verificar, captura, screenshot, responsive, celular, consola, errores, Playwright, regression.
---

# Pruebas en navegador — Gelato Mix

Esta skill se apoya en la skill oficial `webapp-testing` (Playwright en Python) y agrega la batería de pruebas del proyecto.

## Prueba de humo del proyecto

```bash
python3 tests/smoke_test.py            # todo
python3 tests/smoke_test.py --shots    # además guarda capturas en tests/screenshots/
```

El script levanta un servidor local en un puerto libre, abre Chromium sin ventana y revisa:

1. Que la página cargue sin errores de JavaScript (`pageerror`).
2. Que haya 58 productos y que el conteo por línea sea correcto (Sin Azúcar = 13, Tradicionales = 13).
3. Que el buscador por palabras funcione: "sin azucar fresa" → "Fresa Sin Azúcar".
4. Que **con el carrito vacío**, el botón flotante abra `https://wa.me/573017615114` sin texto.
5. Que al agregar productos el contador se actualice.
6. Que el mensaje de WhatsApp lleve saludo, productos, total, "por cotizar" para Sin Azúcar y la ciudad.
7. Que no haya scroll horizontal en 390 px (celular).
8. Que existan las secciones clave (`#catalogo`, `#kits`, `#rentabilidad`, `#preparacion`, `#maquinas`, `#academia`, `#preguntas`).

Sale con código 0 si todo pasa y 1 si algo falla, y muestra qué falló.

## Reglas

- **Nunca abras WhatsApp de verdad.** La prueba reemplaza `window.open` y lee la URL generada.
- **WebGL**: en el entorno de la nube Chromium usa SwiftShader (`--use-gl=angle --use-angle=swiftshader`). Es lento, así que las animaciones 3D se miden con tiempos generosos; no confundas lentitud con un error.
- Las fuentes de Google pueden no cargar sin internet; eso no es un fallo de la página.
- Si cambiaste precios o productos a propósito, actualiza los valores esperados en `tests/smoke_test.py` en el mismo cambio.
- Si agregas una función nueva (por ejemplo un filtro), agrega su verificación al script.

## Pruebas manuales que no cubre el script

- Escanear el QR con un celular real.
- Enviar un pedido real de prueba por WhatsApp; esto lo hace el dueño, no tú.
- Revisar en Safari de iPhone, porque WebGL y video se comportan distinto.

## Requisitos

- Python 3 con `playwright` (`pip install playwright` y `python -m playwright install chromium`). En el entorno de Claude Code en la nube ya vienen instalados.
- No agregues `package.json` ni dependencias de Node solo para las pruebas.
