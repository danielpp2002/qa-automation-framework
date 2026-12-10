# Matriz de casos de prueba

Trazabilidad entre requisitos, casos y pruebas automatizadas. `[API]` = `tests/api`, `[UI]` = `tests/ui`.

| ID | Requisito | Caso | Tipo | Resultado esperado | Automatizado en |
|---|---|---|---|---|---|
| CP-01 | Autenticación | Registro con datos válidos | Positivo | 201, token JWT y rol `USER` | [API] `test_registro_exitoso_devuelve_token_y_rol_user` |
| CP-02 | Autenticación | Registro con correo existente (otra capitalización) | Negativo | 409 | [API] `test_registro_con_correo_duplicado_sin_distinguir_mayusculas` |
| CP-03 | Autenticación | Login con clave incorrecta o usuario inexistente | Negativo / seguridad | 401 con el mismo mensaje en ambos casos | [API] `test_login_invalido_devuelve_401_con_mensaje_generico` |
| CP-04 | Autenticación | Token malformado, con firma inválida, vacío o manipulado | Seguridad | 401 | [API] `test_token_invalido_devuelve_401`, `test_token_manipulado_devuelve_401` |
| CP-05 | Autenticación | La respuesta no expone el hash de la contraseña | Seguridad | Sin campos `password*` | [API] `test_la_respuesta_no_expone_el_hash_de_la_clave` |
| CP-06 | Autenticación | Login y logout desde la UI | E2E | Redirección correcta | [UI] `test_login_exitoso_muestra_el_listado`, `test_cerrar_sesion` |
| CP-07 | Autenticación | Ruta protegida sin sesión | E2E | Redirige a `/login` | [UI] `test_ruta_protegida_redirige_a_login` |
| CP-08 | Tickets | Crear ticket válido | Positivo | 201, estado `OPEN`, sin agente | [API] `test_crear_ticket_valido`, [UI] `test_usuario_crea_ticket_desde_la_ui` |
| CP-09 | Tickets | Título en límites 5 y 150 | Valores límite | 201 | [API] `test_titulo_en_valores_limite_validos` |
| CP-10 | Tickets | Título 4 / 151 / vacío / nulo, descripción corta / 4001, prioridad nula, categoría vacía | Valores límite / negativo | 400 con `fieldErrors` del campo | [API] `test_campos_invalidos_devuelven_400_con_detalle` |
| CP-11 | Tickets | Prioridad fuera de catálogo (`URGENT`, `low`, `1`) | Negativo | 400 | [API] `test_prioridad_fuera_del_catalogo_devuelve_400` (detectó [BUG-001](bugs/BUG-001-prioridad-numerica.md)) |
| CP-12 | Tickets | JSON mal formado | Negativo | 400 | [API] `test_json_mal_formado_devuelve_400` |
| CP-13 | Tickets | Validaciones del formulario en la UI | E2E | Mensajes por campo, no se envía | [UI] `test_validaciones_del_formulario_de_ticket` |
| CP-14 | Flujo de estados | Matriz completa de 36 transiciones | Tabla de estados | Válidas 200, inválidas 422 | [API] `test_matriz_de_transiciones` |
| CP-15 | Flujo de estados | Iniciar atención sin agente asignado | Regla de negocio | 422 | [API] `test_no_se_puede_iniciar_atencion_sin_agente`, [UI] `test_agente_atiende_y_resuelve_ticket` |
| CP-16 | Flujo de estados | Resolver registra `resolvedAt`; reabrir la limpia | Regla de negocio | Fecha presente / nula | [API] `test_resolver_registra_fecha_y_reabrir_la_limpia` |
| CP-17 | Flujo de estados | Ticket cerrado no admite comentarios ni reasignación | Regla de negocio | 422 | [API] `test_flujo_completo_usuario_y_agente`, `test_no_se_puede_asignar_ticket_cerrado` |
| CP-18 | Asignación | Asignar a un usuario final o a un id inexistente | Negativo | 422 / 404 | [API] `test_no_se_puede_asignar_a_un_usuario_final`, `test_asignar_a_agente_inexistente_devuelve_404` |
| CP-19 | SLA | Fecha límite por prioridad (2/8/24/72 h) | Positivo | `dueAt - createdAt` correcto | [API] `test_fecha_limite_segun_prioridad` |
| CP-20 | SLA | Cambio de prioridad recalcula SLA | Regla de negocio | `dueAt` actualizado | [API] `test_cambiar_prioridad_recalcula_sla_desde_la_creacion` |
| CP-21 | Permisos | Usuario no accede a tickets ajenos | Seguridad | 404, no aparece en el listado | [API] `test_usuario_no_ve_tickets_de_otro_usuario`, `test_listado_de_usuario_solo_contiene_sus_tickets` |
| CP-22 | Permisos | Operaciones reservadas al soporte con rol `USER` | Seguridad | 403 | [API] `test_operaciones_reservadas_al_soporte` |
| CP-23 | Permisos | Autor cancela su ticket; no puede iniciar atención | Regla de negocio | 200 / botón no visible | [API] `test_autor_puede_cancelar_su_ticket`, [UI] `test_usuario_solo_puede_cancelar_su_ticket` |
| CP-24 | Comentarios | Comentarios internos ocultos al usuario | Seguridad | El usuario solo ve los públicos | [API] `test_comentarios_internos_no_son_visibles_para_el_usuario`, [UI] `test_comentario_interno_oculto_para_el_usuario_en_la_ui` |
| CP-25 | Búsqueda | Texto sin distinguir mayúsculas, filtros combinados | Positivo | Resultados correctos | [API] `test_busqueda_por_texto_no_distingue_mayusculas`, `test_filtro_combinado_texto_y_prioridad`, [UI] `test_busqueda_y_filtros_en_el_listado` |
| CP-26 | Búsqueda | Paginación sin registros repetidos y orden descendente | Positivo | Páginas disjuntas, orden por fecha | [API] `test_paginacion`, `test_orden_por_fecha_de_creacion_descendente` |
| CP-27 | Búsqueda | Filtro inválido y tamaño de página fuera de rango | Negativo | 400 / tamaño ajustado a 1-100 | [API] `test_filtro_con_valor_invalido_devuelve_400`, `test_tamano_de_pagina_fuera_de_rango_se_ajusta` |
| CP-28 | Dashboard | Acceso solo para soporte; datos iguales en UI y API | Positivo / seguridad | 200 / 403, KPIs coinciden | [API] `test_soporte_accede_al_dashboard`, [UI] `test_dashboard_coincide_con_la_api`, `test_usuario_final_no_ve_el_dashboard` |
| CP-29 | Contratos | Respuestas cumplen el esquema JSON | Contrato | Validación jsonschema | [API] `test_contrato_*` |
