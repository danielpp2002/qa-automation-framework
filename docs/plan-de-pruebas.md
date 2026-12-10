# Plan de pruebas: Sistema Helpdesk

| Campo | Valor |
|---|---|
| Sistema bajo prueba | [helpdesk-api](https://github.com/danielpp2002/helpdesk-api) v1.0.0 y [helpdesk-web](https://github.com/danielpp2002/helpdesk-web) v1.0.0 |
| Responsable | Daniel Andrés Peña Pérez |
| Tipo de pruebas | Funcionales, API, UI end-to-end, seguridad (autenticación/autorización), contrato |
| Herramientas | Python 3.13, Pytest, Playwright, Requests, jsonschema, Faker, GitHub Actions |

## 1. Objetivo

Verificar que el sistema de mesa de ayuda cumple los requisitos funcionales de gestión de tickets, las reglas de negocio del flujo de estados y SLA, y las restricciones de acceso por rol, tanto en la API como en la interfaz web.

## 2. Alcance

**Incluido**

- Registro, inicio de sesión y validación de tokens JWT.
- Creación de tickets y validación de campos (partición de equivalencia y valores límite).
- Máquina de estados: las 36 combinaciones origen → destino.
- Cálculo de SLA por prioridad y recálculo al cambiar la prioridad.
- Permisos por rol (`USER`, `AGENT`, `ADMIN`) y aislamiento de datos entre usuarios.
- Comentarios públicos e internos.
- Búsqueda, filtros, ordenamiento y paginación.
- Contratos JSON de las respuestas.
- Flujos críticos en la interfaz web con Chromium.

**Excluido**

- Pruebas de carga y rendimiento.
- Compatibilidad con navegadores distintos de Chromium.
- Pruebas de accesibilidad automatizadas.

## 3. Estrategia

| Nivel | Enfoque | Ubicación |
|---|---|---|
| API | Caja negra sobre HTTP, datos únicos por prueba, aserciones de código, cuerpo y esquema | `tests/api` |
| UI E2E | Page Object Model con Playwright, preparación de datos por API para pruebas rápidas y estables | `tests/ui` |
| Consistencia UI ↔ API | La UI ejecuta la acción y la API confirma el estado persistido | `tests/ui/test_tickets_ui.py` |

**Técnicas de diseño de casos**

- **Partición de equivalencia y valores límite**: longitud de título (4, 5, 150, 151), descripción (corta, 4001), valores de catálogo.
- **Tabla de transición de estados**: matriz completa 6 × 6 parametrizada.
- **Tabla de decisión de permisos**: operación × rol.
- **Pruebas negativas**: tokens manipulados, JSON mal formado, recursos inexistentes, enumeración de usuarios.

## 4. Criterios

- **Entrada**: la API responde `UP` en `/actuator/health` (el framework lo verifica antes de empezar y aborta con un mensaje claro si no).
- **Salida**: 100 % de las pruebas `smoke` aprobadas y ningún defecto crítico o alto abierto.
- **Suspensión**: falla del entorno (API o base de datos no disponible).

## 5. Ambientes y datos

- Ambiente efímero en GitHub Actions: PostgreSQL 17 como servicio, la API y el frontend compilados desde sus repositorios.
- Usuarios semilla (`agente@helpdesk.dev`, `admin@helpdesk.dev`) y usuarios finales creados al vuelo con correos únicos (Faker, locale `es_CO`), de modo que las pruebas son independientes y pueden ejecutarse en paralelo.

## 6. Ejecución y reportes

| Disparador | Suite |
|---|---|
| Push / pull request | Completa |
| Programada (lun-vie 6:00 a. m. COT) | Completa |
| Manual (`workflow_dispatch`) | Por marcador: `smoke`, `regression`, `api`, `ui`, `security`, `contract` |

Cada ejecución publica un reporte HTML (pytest-html), un JUnit XML, trazas y capturas de Playwright de las pruebas fallidas, y un resumen en la página del workflow.

## 7. Riesgos

| Riesgo | Mitigación |
|---|---|
| Pruebas inestables por tiempos de carga | Esperas automáticas de Playwright; nada de `sleep` fijos |
| Dependencia entre pruebas | Datos únicos por prueba y fixtures con alcance de función |
| Cambios de UI rompen selectores | Selectores por rol, etiqueta y `data-testid` dentro de Page Objects |

## 8. Resultados

- **116 casos automatizados** (103 de API, 13 de UI) en unos 8 segundos con 4 workers.
- **1 defecto encontrado y corregido**: [BUG-001](bugs/BUG-001-prioridad-numerica.md).
