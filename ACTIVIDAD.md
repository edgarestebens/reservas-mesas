# ACTIVIDAD · Encuentro 9

## Propósito y preparación

Primero recorran el refactor de reservas de E7–E8. Después, en equipos de unas cinco personas, elijan una propuesta de sus integrantes y construyan su primera operación. Necesitan Python, el proyecto abierto y un entorno con requirements-dev.txt instalado. Usen datos ficticios. Una persona ejecuta y comparte pantalla, las demás predicen, escriben pruebas, revisan y registran. Roten los roles después de la pausa.

## A. Recorrido del refactor de reservas · 50 minutos

Trabajamos primero con la aplicación de reservas de los encuentros 7 y 8, reorganizada en Encuentro-9. Abran la raíz de Encuentro-9. La base del proyecto propio se utilizará después de este recorrido.

1. Reconozcan lo que ya funciona: CRUD, validación de cruces, persistencia y permisos. Esos comportamientos deben conservarse.
2. Abran `../referencia/main_antes.py`: identifiquen arranque, rutas y acceso al servicio en la estructura anterior. Es una referencia de lectura, no un archivo para ejecutar.
3. Ejecuten `python -m pytest -q` desde Encuentro-9. Las pruebas se ejecutan sobre la versión refactorizada y protegen los comportamientos anteriores.
4. Comparen con `app/main.py`, `app/routes.py`, `app/dependencies.py` y `app/factory.py`. Sigan una creación desde la ruta hasta el servicio y el repositorio.
5. Expliquen qué construye `create_app`, cuándo se conecta `lifespan` y cómo la prueba entrega una dependencia simulada. Ejecuten `python -m pytest test_structure.py -q`.
6. Revisen configuración y logging. Ejecuten `python -m pytest test_api.py -q -s` y relacionen los eventos de aceptación y conflicto con la regla.

Registren una responsabilidad que cambió de ubicación, un comportamiento que permanece igual y la prueba que lo protege. Cierre: pueden explicar la estructura más madura y su beneficio sin atribuir nuevas reglas al refactor. La comparación de Factory, Strategy y Singleton no exige usarlos todos.

## B. Proyecto del equipo: selección y casos · 15 minutos

Tras completar el recorrido de reservas, formen equipos de unas cinco personas y elijan una propuesta de sus integrantes. Dediquen 3 minutos a la selección, 3 a concretar casos, 5 a adaptar las pruebas y 4 al registro y cierre. Después comienza la pausa.

Completen aquí: nombre del equipo e integrantes; necesidad; usuario; entidad principal; operación; entrada mínima; regla; resultado esperado; una exclusión.

Escriban un caso aceptado y uno rechazado con datos concretos y estado esperado. Una buena regla puede contradecirse con una entrada específica. La muestra de registro exige nombre con texto y cantidad entera positiva; reemplácenla por su propia regla.

Abran `base-equipo` como proyecto independiente. Adapten `test_service.py` y ejecuten `python -m pytest -q` desde esa carpeta. Al inicio hay 2 fallos esperados por NotImplementedError y 1 prueba aprobada de /health. Los fallos provienen de la operación pendiente, no de la instalación.

Anoten: caso válido / entrada / salida / estado; caso inválido / entrada / error / estado conservado. Expliquen qué defecto detectaría cada prueba. No omitan pruebas ni cambien su resultado esperado para hacerlas pasar.

Cierre: una propuesta seleccionada, una operación acotada y dos criterios comprensibles. Si necesitan más tiempo para adaptar las pruebas, conserven los casos escritos y retómenlas al comenzar la construcción después de la pausa.

## C. Construcción · 50 minutos

1. Implementen la operación en app/service.py. Validar antes de guardar.
2. Ejecuten pruebas, lean el primer fallo y corrijan una causa a la vez.
3. Otra persona explica cómo llega la entrada al servicio y al repositorio.
4. Cuando los dos casos propios pasen, adapten app/main.py y comprueben la operación por /docs.
5. Si el flujo ya está estable, conecten MongoDB usando lo trabajado en E5–E8. Mantengan los nombres de variables Atlas y una colección de práctica separada. Comprueben guardar y volver a consultar.

Registren: archivos cambiados, comando, resultado, dificultad, cambio de rol y explicación individual. Identifiquen explícitamente memoria, simulación, conexión Atlas o remoto según lo que ejecutaron.

Cierre mínimo E9: una operación propia y dos pruebas significativas. La memoria es temporal; no acredita persistencia MongoDB ni completa el alcance final.

## D. Revisión y mejora · 20 minutos

Intercambien una evidencia con otro equipo sin compartir .env. Revisen necesidad, regla, pruebas y responsabilidades. Escriban un hallazgo concreto, apliquen una mejora y reejecuten. Registren el archivo cambiado y el antes/después. No sumen funcionalidades nuevas durante esta revisión.

Cierre: una observación aplicada y un resultado comprobado. Cada integrante explica una parte del flujo.

## E. Continuidad al encuentro 10 · 10 minutos

Anoten una prioridad, quién coordina, quién revisa y cómo comprobarán que funciona. El objetivo final conserva CRUD, validaciones, regla, operación protegida, MongoDB comprobado o pendiente explícito, pruebas, muestra de CI y README reproducible. No se exige frontend. No presenten el hito parcial de hoy como aplicación final.

## Alcance elegido por el equipo

- Necesidad: reservar mesas de restaurante sin cruzar horarios ni superar la capacidad.
- Usuario: recepción del restaurante, con datos ficticios.
- Entidades: mesa como catálogo y reserva como operación principal.
- Regla: una mesa no admite dos reservas que se crucen; los comensales no superan la capacidad.
- Exclusión de este corte: seguridad (JWT, roles y operación protegida). Queda para el siguiente paso.
