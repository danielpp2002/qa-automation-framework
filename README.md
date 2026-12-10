# QA Automation Framework · Helpdesk

[![QA Automation](https://github.com/danielpp2002/qa-automation-framework/actions/workflows/ci.yml/badge.svg)](https://github.com/danielpp2002/qa-automation-framework/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB)
![Pytest](https://img.shields.io/badge/Pytest-9-0A9EDC)
![Playwright](https://img.shields.io/badge/Playwright-1.65-2EAD33)
![Tests](https://img.shields.io/badge/pruebas-116-brightgreen)

Framework de **automatización de pruebas** de API y de interfaz web para el sistema [Helpdesk](https://github.com/danielpp2002/helpdesk-api). Combina pruebas de API REST con Requests y pruebas end-to-end con Playwright bajo el patrón **Page Object Model**, se ejecuta en paralelo y corre automáticamente en GitHub Actions contra un ambiente efímero.

> *Test automation framework (Python, Pytest, Playwright, Requests) for a helpdesk system: 103 API tests and 13 UI end-to-end tests covering authentication, role-based access, a full state-transition matrix, boundary values, SLA rules and JSON contracts. Runs in parallel in ~8 s and in CI against an ephemeral environment. It found a real defect ([BUG-001](docs/bugs/BUG-001-prioridad-numerica.md)) that was fixed upstream.*

## Resultados

| Suite | Pruebas |
|---|---|
| API (`-m api`) | 103 |
| UI end-to-end (`-m ui`) | 13 |
| Seguridad (`-m security`) | 25 |
| Contratos JSON (`-m contract`) | 4 |
| Smoke (`-m smoke`) | 12 |
| **Total** | **116**, unos 8 s con 4 workers |

🐞 **Defecto encontrado:** la suite detectó que la API aceptaba `"priority": "1"` como prioridad válida (ordinal del enum), lo que asignaba un SLA equivocado. Se documentó en [BUG-001](docs/bugs/BUG-001-prioridad-numerica.md) y se corrigió en helpdesk-api con su prueba de regresión.

## Documentación de QA

- 📋 [Plan de pruebas](docs/plan-de-pruebas.md): alcance, estrategia, técnicas de diseño, criterios de entrada y salida, riesgos.
- ✅ [Matriz de casos de prueba](docs/casos-de-prueba.md): 29 casos trazados a requisitos y a la prueba automatizada que los cubre.
- 🐞 [Reporte de defecto BUG-001](docs/bugs/BUG-001-prioridad-numerica.md)

## Qué se prueba

| Área | Técnica | Ejemplos |
|---|---|---|
| Autenticación | Negativas y seguridad | Tokens manipulados, firma inválida, mensajes que no permiten enumerar usuarios, no exposición del hash |
| Validación de entradas | Partición de equivalencia y **valores límite** | Título de 4, 5, 150 y 151 caracteres; catálogos; JSON mal formado |
| Flujo de estados | **Tabla de transición** | Las 36 combinaciones origen → destino parametrizadas (válidas 200, inválidas 422) |
| SLA | Reglas de negocio | Fecha límite por prioridad y recálculo al cambiarla |
| Autorización | **Tabla de decisión** rol × operación | `USER` recibe 403 en operaciones de soporte y 404 en tickets ajenos |
| Privacidad | Seguridad | Comentarios internos invisibles para el usuario (API y UI) |
| Búsqueda | Funcional | Filtros combinados, paginación sin duplicados, orden, límites de tamaño |
| Contratos | **JSON Schema** | Ticket, página, usuario, error, dashboard |
| UI E2E | Page Object Model | Login, creación con validaciones, atención completa por el agente, dashboard = API |

## Arquitectura

```
helpdesk_qa/
├── config.py            Configuración por variables de entorno / .env
├── api/client.py        Cliente de la API con métodos de negocio y logging de peticiones
├── pages/               Page Objects (login, listado, nuevo ticket, detalle, dashboard)
├── data/factories.py    Datos de prueba únicos con Faker (es_CO)
└── schemas/             Contratos JSON Schema de las respuestas
tests/
├── conftest.py          Fixtures: clientes por rol, usuarios aislados, tickets preparados, login en UI
├── api/                 Pruebas de API (auth, validación, flujo, SLA, permisos, búsqueda y contratos)
└── ui/                  Pruebas end-to-end con Playwright
docs/                    Plan de pruebas, matriz de casos, reportes de defectos
.github/workflows/       Pipeline de CI con ambiente efímero
```

**Decisiones de diseño**

- **Pruebas independientes**: cada prueba crea sus propios usuarios y tickets, así que se pueden ejecutar en paralelo y en cualquier orden.
- **Preparación por API, verificación por UI**: las pruebas E2E preparan los datos con la API (rápido y estable) y ejercitan en el navegador solo lo que se quiere validar.
- **Selectores robustos**: por rol accesible, etiqueta y `data-testid`, encapsulados en Page Objects.
- **Falla rápido**: si la API no responde, la ejecución se detiene con un mensaje claro en lugar de cientos de errores.
- **Diagnóstico**: cada petición HTTP queda en el log; en UI se guardan traza y captura de las pruebas fallidas.

## Ejecución local

1. Levanta el sistema bajo prueba:

   ```bash
   # helpdesk-api
   docker compose up -d
   # helpdesk-web
   npm install && npm run dev
   ```

2. Instala y ejecuta el framework:

   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   python -m playwright install chromium
   cp .env.example .env

   pytest                          # todo
   pytest -m smoke                 # smoke
   pytest -m "api and security"    # combinaciones de marcadores
   pytest -n 4                     # en paralelo
   pytest -m ui --headed           # ver el navegador
   pytest --html=reports/report.html --self-contained-html
   ```

## Integración continua

El workflow [`ci.yml`](.github/workflows/ci.yml):

1. Levanta **PostgreSQL** como servicio.
2. Clona y arranca **helpdesk-api** y **helpdesk-web** desde sus repositorios.
3. Ejecuta la suite en paralelo con Chromium.
4. Publica el **reporte HTML**, el **JUnit XML**, las trazas y capturas de fallos, y un resumen en la página del workflow.

Se ejecuta en cada push y pull request, de lunes a viernes a las 6:00 a. m. (hora Colombia) y manualmente filtrando por marcador.

## Autor

**Daniel Andrés Peña Pérez** · Ingeniero de Sistemas (UNAB)
[LinkedIn](https://www.linkedin.com/in/daniel-andres-peña-perez-bb6097213/) · [GitHub](https://github.com/danielpp2002)
