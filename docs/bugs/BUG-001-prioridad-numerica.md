# BUG-001: La API acepta valores numéricos en el campo `priority`

| Campo | Valor |
|---|---|
| Estado | ✅ Corregido y verificado |
| Severidad | Media |
| Prioridad | Alta |
| Componente | helpdesk-api, `POST /api/tickets` |
| Detectado por | `tests/api/test_ticket_validation.py::test_prioridad_fuera_del_catalogo_devuelve_400[1]` |
| Ambiente | helpdesk-api 1.0.0, Java 21, PostgreSQL 16 |

## Descripción

Al crear un ticket con `"priority": "1"` la API responde **201 Created** y guarda el ticket con prioridad `MEDIUM`. El valor se interpreta como el **índice (ordinal)** del enum en lugar de rechazarse.

## Pasos para reproducir

1. Iniciar sesión y obtener un token.
2. Enviar:

   ```http
   POST /api/tickets
   Authorization: Bearer <token>
   Content-Type: application/json

   {"title": "Prueba prioridad", "description": "Descripción de prueba", "priority": "1", "category": "General"}
   ```

## Resultado esperado

`400 Bad Request`, porque `"1"` no pertenece al catálogo `LOW | MEDIUM | HIGH | CRITICAL`.

## Resultado obtenido

`201 Created` con `"priority": "MEDIUM"`.

## Impacto

- Un cliente con un error de mapeo crearía tickets con una prioridad que el usuario no eligió, y con un **SLA equivocado** (24 h en lugar de, por ejemplo, 2 h para un incidente crítico).
- Si el orden del enum cambia en el futuro, los mismos datos producirían prioridades distintas.

## Causa raíz

Jackson permite por defecto deserializar enums a partir de números (`EnumFeature.FAIL_ON_NUMBERS_FOR_ENUMS = false`).

## Corrección

En `application.yml` de helpdesk-api:

```yaml
spring:
  jackson:
    datatype:
      enum:
        fail-on-numbers-for-enums: true
```

Se agregó la prueba de regresión `HelpdeskApiIntegrationTest.rejectsNumericEnumValues` en la API, y el caso parametrizado de este framework pasa a verde.
