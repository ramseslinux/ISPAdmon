---
name: "ISPAdmon NOC Design System"
description: "Sistema de diseño empresarial para la consola operativa, comercial y de infraestructura WISP/ISP de ISPAdmon en modo claro y oscuro."
---

## Overview

ISPAdmon es una plataforma SaaS empresarial para la administración integral de proveedores de servicios de Internet (WISP/ISP). Su lenguaje visual combina **precisión técnica de centro de operaciones de red (NOC)** con la **claridad operativa de un sistema comercial y financiero**, transmitiendo control total, seguridad, confiabilidad y madurez tecnológica.

La interfaz está optimizada para operadores y administradores que gestionan cientos o miles de clientes, servicios PPPoE/HotSpot, pagos y trabajos de aprovisionamiento en MikroTik RouterOS v7 todos los días. Evita ornamentos innecesarios y prioriza la legibilidad de datos, la jerarquía de estados reales y la separación estricta entre operaciones activas y módulos en preparación.

## Colors

La paleta parte de un **Azul Tecnológico Profundo** para la identidad y navegación estructural, combinado con **Azul Eléctrico** para acciones primarias y foco interactivo, **Gris Grafito** para superficies de navegación lateral, y **Blancos y Grises Fríos** para las áreas de trabajo. Los colores semánticos (**Verde**, **Ámbar**, **Rojo**) se reservan exclusivamente para estados operativos, alertas de red y validaciones.

El modo oscuro no es una inversión automática: utiliza azules pizarra profundos (`#031427` y `#0B1C30`) para evitar la halación de texto blanco sobre negro puro y mantener la fatiga visual baja en turnos prolongados de monitoreo.

```yaml
colors:
  brand-navy: "#0F2942"
  electric-blue: "#1D63ED"
  light:
    primary: "#004BC3"
    on-primary: "#FFFFFF"
    primary-container: "#1D63ED"
    on-primary-container: "#FFFFFF"
    secondary: "#314863"
    on-secondary: "#FFFFFF"
    secondary-container: "#D1E4FF"
    on-secondary-container: "#0F2942"
    tertiary: "#973500"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#FFEDE7"
    on-tertiary-container: "#5A1C00"
    success: "#15803D"
    on-success: "#FFFFFF"
    success-container: "#DCFCE7"
    on-success-container: "#14532D"
    warning: "#B45309"
    on-warning: "#FFFFFF"
    warning-container: "#FEF3C7"
    on-warning-container: "#78350F"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#F4F6F9"
    on-background: "#0B1C30"
    surface: "#F8F9FF"
    surface-dim: "#E2E8F0"
    surface-bright: "#FFFFFF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#EFF4FF"
    surface-container: "#E5EEFF"
    surface-container-high: "#DCE9FF"
    surface-container-highest: "#D3E4FE"
    on-surface: "#0B1C30"
    surface-variant: "#DFE2F4"
    on-surface-variant: "#38485D"
    outline: "#505F76"
    outline-variant: "#C3C6D7"
    sidebar: "#111C2D"
    on-sidebar: "#E2E8F0"
    sidebar-muted: "#94A3B8"
    sidebar-active: "#1D63ED"
    on-sidebar-active: "#FFFFFF"
  dark:
    primary: "#8BA8FF"
    on-primary: "#00184A"
    primary-container: "#1D63ED"
    on-primary-container: "#FFFFFF"
    secondary: "#B0C9E8"
    on-secondary: "#0F2942"
    secondary-container: "#19324B"
    on-secondary-container: "#D1E4FF"
    tertiary: "#FFB599"
    on-tertiary: "#5A1C00"
    tertiary-container: "#7F2B00"
    on-tertiary-container: "#FFEDE7"
    success: "#4ADE80"
    on-success: "#052E16"
    success-container: "#14532D"
    on-success-container: "#DCFCE7"
    warning: "#FBBF24"
    on-warning: "#451A03"
    warning-container: "#78350F"
    on-warning-container: "#FEF3C7"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000A"
    on-error-container: "#FFDAD6"
    background: "#031427"
    on-background: "#E2E8F0"
    surface: "#07172B"
    surface-dim: "#031427"
    surface-bright: "#1B2B3F"
    surface-container-lowest: "#041120"
    surface-container-low: "#0B1C30"
    surface-container: "#102238"
    surface-container-high: "#182C45"
    surface-container-highest: "#213854"
    on-surface: "#E2E8F0"
    surface-variant: "#213145"
    on-surface-variant: "#B7C8E1"
    outline: "#8292AA"
    outline-variant: "#2C3D55"
    sidebar: "#041120"
    on-sidebar: "#E2E8F0"
    sidebar-muted: "#94A3B8"
    sidebar-active: "#1D63ED"
    on-sidebar-active: "#FFFFFF"
```

## Typography

Se utiliza una tríada tipográfica técnica de alta legibilidad: **Red Hat Display** para encabezados y métricas clave, **Commissioner** para interfaz, tablas y lectura operativa prolongada, y **Reddit Mono** para direcciones IP, MAC, identificadores de trabajos, nombres de usuario PPPoE/HotSpot y montos tabulares. Todos los números financieros, velocidades en Mbps, fechas y contadores aplican `tabular-nums`.

```yaml
typography:
  display-lg:
    fontFamily: "Red Hat Display"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Red Hat Display"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Red Hat Display"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Red Hat Display"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.15px
  title-lg:
    fontFamily: "Red Hat Display"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  title-md:
    fontFamily: "Commissioner"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Commissioner"
    fontSize: 15px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  body-md:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.2px
  label-sm:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 14px
    letterSpacing: 0.3px
  mono-md:
    fontFamily: "Reddit Mono"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "Reddit Mono"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

La aplicación utiliza un **App Shell de escritorio** con barra lateral izquierda fija de `264px` (`sidebar`), barra superior contextual de `64px` con breadcrumbs, búsqueda global, selector de periodo, notificaciones y perfil del operador, y un área principal fluida organizada en una retícula de 12 columnas con ritmo estricto de `4px`/`8px`. En tabletas y móviles, el menú lateral se colapsa en un cajón deslizable y las retículas de tarjetas se apilan en 1 o 2 columnas.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 40px
  page-margin: 24px
```

## Elevation & Depth

La jerarquía visual se construye mediante **capas tonales y bordes sutiles** (`outline-variant` de 1px), evitando sombras pesadas que saturen tablas y paneles de datos. En modo claro, las tarjetas y tablas descansan sobre `surface-container-lowest` (`#FFFFFF`) encima de `background` (`#F4F6F9`). En modo oscuro, las superficies se elevan progresivamente de `background` (`#031427`) a `surface-container-low` (`#0B1C30`) y `surface-container` (`#102238`) con bordes `dark-outline-variant` (`#2C3D55`).

## Shapes

Lenguaje geométrico sobrio y funcional. Los botones e inputs usan radios de `8px` (`DEFAULT`), las tarjetas y tablas `12px` (`md`), los paneles modales `16px` (`lg`), y las etiquetas de estado o avatares `9999px` (`full`).

```yaml
rounded:
  sm: 4px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  full: 9999px
```

## Motion & Micro-interaction

Las transiciones son rápidas y mecánicas: cambios de estado en botones, filas de tabla y pestañas responden en `120ms`, mientras que paneles contextuales o cajones laterales entran en `220ms` con desaceleración suave. Ningún elemento se anima de forma decorativa ni en bucle continuo.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 220ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tono:** Directo, técnico, confiable y en español de México (`es-MX`). Evita adjetivos de marketing y frases genéricas.
- **Capitalización:** Tipo oración (`Sentence case`) en títulos de sección, botones, encabezados de tabla y etiquetas.
- **Terminología exacta del dominio:** Usar los términos reales del backend: `Clientes`, `Servicios`, `Planes`, `Pagos`, `Trabajos de aprovisionamiento` (`provisioning_jobs`), `MikroTik`, `RamAI`, `Soporte técnico` (marcado como `Próximamente` / `Migración pendiente` cuando corresponda).
- **Acciones:** Verbos específicos orientados al resultado (`Consultar detalle`, `Verificar vencidos`, `Sincronizar estado`, `Exportar cuando esté disponible`). Nunca usar `Enviar` u `OK` genéricos.
- **Datos y unidades:** Moneda en `MXN` (`$500.00 MXN`), velocidades en `Mbps` (`100 Mbps / 20 Mbps`), fechas en formato `DD/MM/YYYY HH:mm`. Distinguir siempre entre datos reales conectados y datos de ejemplo o módulos pendientes de migración/endpoint.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
