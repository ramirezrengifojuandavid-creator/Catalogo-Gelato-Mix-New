---
name: fullstack-engineering
description: Arquitectura y desarrollo full-stack para Gelato Mix (catálogo web estático en Vercel). Úsala al cambiar la estructura del sitio, separar el index.html en módulos, agregar un backend, una API, una base de datos, un panel de administración o inventario, mover precios y productos a datos externos, o planear cómo escalar el proyecto. También para refactorizar, depurar errores de JavaScript, revisar la carga de módulos de three.js o decidir entre seguir estático o agregar servidor. Palabras clave — arquitectura, backend, API, base de datos, Supabase, refactor, escalar, panel admin, inventario, architecture, database, serverless.
---

# Ingeniería full-stack — Gelato Mix

Lee primero `CLAUDE.md` en la raíz: tiene la arquitectura actual, las reglas de seguridad y los comandos.

## Cómo es el proyecto hoy

- **Sitio estático de un solo archivo**: `index.html` contiene HTML, CSS y JavaScript. No hay paso de compilación ni `package.json`.
- **Recursos**: `media/` (video e imagen de preparación) y `vendor/` (three.js r160, addons y la fuente Lilita One). Se cargan con rutas relativas `./vendor/...`.
- **Tres bloques de script** dentro de `index.html`:
  1. Script clásico: datos (`PRODUCTS`, `LINES`, `PROMO`, `FAQS`, `ACADEMIA`), catálogo, carrito, promoción 20 + 1, Arma tu caja, WhatsApp, calculadora y etiquetas de las bolsas (`paintFront`, `paintBack`).
  2. Módulo three.js de las máquinas (sección `#maquinas`) y de las bolsas 3D (`initPouches`).
  3. Módulo three.js del hero (`#heroStage`, animación con dos sabores y la boquilla central combinada).
- **Despliegue**: GitHub (`Catalogo-Gelato-Mix-New`, rama `main`) → Vercel, que publica solo en cada commit.
- **Sin backend**: el pedido se arma en el navegador y se envía como mensaje de WhatsApp. El carrito y el nombre o ciudad del cliente se guardan en `localStorage` (`gm_cart`, `gm_cName`, `gm_cCity`).

## Principios

1. **Lo más simple que funcione.** El dueño no programa: cualquier paso nuevo de compilación, servicio o variable de entorno tiene que justificarse por una necesidad real del negocio.
2. **No romper el despliegue de arrastrar y soltar.** Si se agrega compilación, el resultado debe seguir siendo una carpeta estática que Vercel sirve sin configuración, o hay que documentar en `CLAUDE.md` el paso exacto.
3. **Los datos comerciales van en un solo lugar.** Precios, productos y kits están en las constantes del script clásico. Si se mueven a un JSON o a una base de datos, se hace una sola vez y se actualiza `CLAUDE.md`.
4. **Degradar con elegancia.** Todo lo 3D tiene respaldo: si no hay WebGL, se usan SVG o la etiqueta plana (`flatPouches`). Cualquier código nuevo de WebGL debe tener su respaldo.
5. **Sin secretos en el cliente.** Ninguna clave privada, token ni contraseña dentro de `index.html`. Si hace falta un backend (Supabase, funciones de Vercel), las claves van en variables de entorno de Vercel.

## Antes de cambiar la arquitectura

- Ubica el código con `grep -n` por nombre de función o constante; `index.html` tiene más de 4.000 líneas.
- Haz los cambios con ediciones puntuales, nunca reescribiendo el archivo entero.
- Si vas a separar módulos (por ejemplo `js/catalog.js`, `css/site.css`), conserva el orden de carga: primero el script clásico, luego el `importmap` y luego los módulos.
- Al agregar un backend, propón primero el plan (qué datos, dónde se guardan, quién edita, cuánto cuesta) y espera aprobación.

## Después de cualquier cambio

1. Corre las pruebas de la skill `browser-testing` (`python3 tests/smoke_test.py`).
2. Revisa la consola: cero errores de página.
3. Revisa en 390 px y en 1440 px de ancho.
4. Actualiza `CLAUDE.md` si cambió la arquitectura, un comando o el despliegue.
