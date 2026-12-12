---
name: web-performance
description: Velocidad y Core Web Vitals (LCP, INP, CLS) del catálogo de Gelato Mix. Úsala al optimizar tiempos de carga, peso de index.html, imágenes y videos, fuentes, three.js y animaciones WebGL, consumo de batería en celular, o cuando el sitio se sienta lento o se trabe. También al agregar imágenes, videos o librerías nuevas, para controlar su costo. Palabras clave — velocidad, lento, rendimiento, performance, carga, Lighthouse, Core Web Vitals, LCP, CLS, INP, optimizar imágenes, WebP, peso.
---

# Rendimiento — Gelato Mix

La mayoría de los visitantes entra desde el celular por un link o un QR. **La primera pantalla debe verse rápido y la página no debe agotar la batería.**

## Presupuesto actual (medir contra esto)

| Recurso | Tamaño aprox. | Nota |
|---|---|---|
| `index.html` | 373 KB | Incluye el logo en base64 (`LOGO`, `LOGOW`) y la imagen de respaldo del hero |
| `vendor/three.module.min.js` | 670 KB | three.js r160, lo cargan los tres módulos WebGL |
| `media/prep.mp4` | 474 KB | Se reproduce solo cuando está en pantalla |
| `vendor/fonts/LilitaOne.ttf` | 28 KB | Solo se usa en las etiquetas de las bolsas |
| Google Fonts | Variable | Fraunces, Manrope y Oswald |

**Regla**: ningún cambio debe subir el peso total más de 10 % sin avisarle al dueño qué gana a cambio.

## Lo que ya está optimizado (no lo deshagas)

- Las animaciones WebGL se pausan fuera de pantalla (`IntersectionObserver` + `setAnimationLoop(null)`) y con la pestaña oculta.
- Un solo renderizador dibuja todas las bolsas visibles del catálogo, a 30 fps como máximo.
- Las texturas de las bolsas tienen límite de memoria (6 en celular, 10 en escritorio).
- Se respeta `prefers-reduced-motion`.
- El video de preparación usa `preload` y se pausa al salir de pantalla.

## Procedimiento de optimización

1. **Medir primero.** Usa Playwright para tomar los tiempos de navegación (`performance.getEntriesByType('navigation')`), LCP con `PerformanceObserver` y el peso transferido. Lighthouse sirve si está disponible, pero no lo instales sin permiso.
2. **Imágenes**: WebP o AVIF, del tamaño en que se muestran, con `width` y `height` declarados (para evitar CLS) y `loading="lazy"` fuera de la primera pantalla.
3. **Videos**: MP4 H.264 de 720p como máximo, sin audio, con `poster`.
4. **Fuentes**: `display=swap` y solo los pesos que se usan.
5. **JavaScript**: no agregues librerías si se puede hacer con lo que hay. three.js ya está cargado: reutilízalo.
6. **WebGL en celular**: `setPixelRatio(Math.min(devicePixelRatio, 2))`, menos segmentos de geometría y pausa fuera de pantalla.

## Verificación

- Corre `python3 tests/smoke_test.py` para confirmar que nada se rompió.
- Reporta el antes y el después: peso total, tiempo de carga y, si se puede, LCP y CLS.
