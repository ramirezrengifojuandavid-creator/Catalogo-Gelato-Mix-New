---
name: ecommerce-conversion
description: Comercio electrónico y conversión para el catálogo de Gelato Mix. Úsala al tocar productos, precios, filtros, buscador, tarjetas, vista rápida, carrito, kits, calculadora de rentabilidad, botones y mensajes de WhatsApp, llamados a la acción, confianza, o cualquier cambio que busque que más visitantes hagan pedidos. También para revisar el embudo de compra o medir conversiones. Palabras clave — catálogo, carrito, checkout, pedido, WhatsApp, precios, productos, kits, conversión, CTA, embudo, ventas, ecommerce, conversion rate.
---

# Comercio y conversión — Gelato Mix

El objetivo del sitio es que un emprendedor o dueño de heladería **arme su pedido y lo envíe por WhatsApp** con el menor esfuerzo. El público son adultos que compran para su negocio: claridad y confianza antes que efectos.

## El embudo actual (no romperlo)

1. Hero → "Explorar catálogo".
2. Catálogo (`#catalogo`): filtros por línea y sabor, buscador por palabras, orden, carrusel de tarjetas con la bolsa 3D y la vista rápida.
3. "Agregar" → contador del carrito; en celular aparece la barra inferior `#mbar`.
4. Carrito (`#cartDrawer`): cantidades, nombre y ciudad (opcionales), vista previa del mensaje.
5. "Enviar pedido por WhatsApp" → `sendToWhatsApp()` → `orderMessage()`.

## Reglas de WhatsApp (pedidas por el dueño)

- Número: `WHATSAPP_NUMBER = "573017615114"`; está en un solo lugar, no lo dupliques.
- **Carrito vacío**: los botones generales (`#fabWa`, `#acaWa`, `#finalWa`) abren el chat **en blanco** (`https://wa.me/573017615114`), sin texto automático.
- **Carrito con productos**: el mensaje lleva un saludo según la hora, la lista numerada con cantidades y subtotales, el total estimado, las bolsas Sin Azúcar "por cotizar", el envío "por cotizar" con la ciudad, y el cierre pidiendo disponibilidad, envío y medios de pago.
- Los botones de una acción puntual ("Reservar cupo" o "Avísenme") sí llevan un texto corto con el motivo.
- Tono profesional, sin emojis de relleno.

## Datos comerciales vigentes

- 58 referencias en seis líneas: Tradicionales (13), Premium (13), Yogurt (10), Sin Azúcar (13, **precio por WhatsApp**, `price:null, quote:true`), Vending (5) y Limpieza (4).
- Costo por cono comunicado: **$600 a $700 con todo incluido**.
- Envíos a toda Colombia; el flete se cotiza por WhatsApp.
- Las máquinas de granizado y de yogurt se eliminaron. No las vuelvas a agregar sin que el dueño lo pida.
- No hay cuentas, puntos ni "Club Gelato": se eliminaron a propósito.

**Nunca cambies precios, productos ni condiciones comerciales sin que el dueño los entregue explícitamente.** Si un dato falta, pregunta; no lo inventes.

## Buenas prácticas de conversión para este público

- Precio y presentación visibles en la tarjeta; el costo por cono como argumento de rentabilidad.
- Un llamado a la acción principal por sección; el de WhatsApp siempre a mano en celular.
- Pruebas de confianza reales (dirección del local, teléfonos, envíos a toda Colombia). Nada de reseñas o cifras inventadas.
- Formularios mínimos: nombre y ciudad son opcionales.
- Cualquier medición (Google Analytics, píxel de Meta) se agrega solo con aprobación del dueño y avisándole qué datos recoge.

## Verificación obligatoria

Corre `python3 tests/smoke_test.py`. Debe pasar:
- el conteo de productos por línea,
- el carrito,
- el mensaje de WhatsApp con carrito lleno,
- el chat en blanco con carrito vacío.

Si cambiaste precios o productos, actualiza también los valores esperados en la prueba.
