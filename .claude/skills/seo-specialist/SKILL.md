---
name: seo-specialist
description: SEO técnico y local para Gelato Mix Distribuidora (Medellín, envíos a toda Colombia). Úsala al trabajar en títulos, meta descripciones, Open Graph, datos estructurados JSON-LD (LocalBusiness, Product, FAQPage), sitemap, robots.txt, URL canónica, indexación en Google Search Console, Google Business Profile, palabras clave o textos pensados para buscadores. Palabras clave — SEO, Google, posicionamiento, indexar, metadatos, schema, datos estructurados, sitemap, robots, búsqueda local, keywords, structured data.
---

# SEO técnico y local — Gelato Mix

## Datos del negocio (fuente única; no inventes otros)

- **Nombre**: Gelato Mix Distribuidora.
- **Qué vende**: mezclas en polvo para helado suave (soft), yogurt helado, línea sin azúcar, bebidas para vending e insumos de limpieza para máquinas.
- **Dirección**: Calle 44 # 80-237, C.C. La Gran Esquina, local 1146, Medellín, Antioquia, Colombia.
- **Teléfonos y WhatsApp**: +57 301 761 5114 y +57 305 240 0668.
- **Instagram**: @gelato.mix.distribuidora.
- **Cobertura**: envíos a toda Colombia.
- **URL pública actual**: https://gelatomixprojectnew.vercel.app/. Si cambia el dominio, actualiza la canónica, el sitemap y Open Graph en el mismo cambio.

Horarios, calificaciones, número de clientes o años de experiencia **no están confirmados**: pide el dato antes de publicarlo en el schema o en el texto.

## Estado actual (auditado; aún sin aplicar)

- Tiene `<title>` y `meta description`.
- Falta `<link rel="canonical">`.
- Faltan las etiquetas Open Graph y Twitter (al compartir por WhatsApp no sale una vista previa rica).
- Falta JSON-LD: LocalBusiness, `OfferCatalog` o `Product` y `FAQPage` (las preguntas ya existen en `FAQS`).
- Faltan `robots.txt` y `sitemap.xml` en la raíz.
- El contenido se pinta con JavaScript: lo crítico para buscadores (nombre, ciudad, líneas, preguntas) debe existir también en el HTML inicial o en el JSON-LD.

## Procedimiento

1. **Metadatos**: título de menos de 60 caracteres y descripción de 140 a 160, ambos con "mezclas para helado suave" y "Medellín".
2. **Open Graph**: `og:title`, `og:description`, `og:image` (imagen de 1200×630 en `media/`), `og:url` y `og:locale=es_CO`.
3. **JSON-LD**: genera LocalBusiness y FAQPage **a partir de las constantes del sitio** (`FAQS`, los datos de arriba), para que no se desincronicen.
4. **Productos**: si se marcan como `Product`, usa los precios reales en COP; los Sin Azúcar van sin precio.
5. **Archivos**: `robots.txt` que permita todo y apunte al sitemap, y un `sitemap.xml` con la URL pública.
6. **Accesibilidad que ayuda al SEO**: un solo `h1`, jerarquía de `h2`, `alt` y `aria-label` descriptivos y `lang="es"`.

## Verificación

- Valida el JSON-LD (que sea JSON válido y tenga `@context` y `@type`); puedes extraerlo con Playwright y hacer `JSON.parse`.
- Después de publicar, el dueño debe enviar el sitemap en Google Search Console. Esa acción la hace él con su cuenta; tú solo le das los pasos.
- No publiques nada sin la aprobación del dueño.
