# Sistema de inventarios

Proyecto Python basado en los tres diagramas UML entregados. No requiere instalar librerías externas: usa `tkinter`, `sqlite3`, `dataclasses` y `unittest`, que forman parte de Python.

## Dónde está cada parte

- `models/`: las entidades del dominio: `Equipo`, `InsumoConsumible`, `Empleado`, `ItemInventario` y `MovimientoHistorial`.
- `states/estado_ciclo_equipo.py`: patrón **State**.
- `factories/item_factory.py`: patrón **Factory Method**.
- `repositories/`: contratos, repositorios en memoria (pruebas) y SQLite (producción).
- `services/inventario_service.py`: reglas del negocio y conexión entre las capas.
- `ui/inventario_app.py`: interfaz Tkinter con tablas reutilizables para Equipos, Consumibles y Empleados; crear y editar abre ventanas independientes.
- `tests/test_inventario.py`: pruebas de las reglas más importantes.
- `main.py`: punto de inicio de la aplicación.

## Cómo ejecutarlo en Visual Studio Code

1. Instala Python 3.11 o superior desde [python.org](https://www.python.org/downloads/). Durante la instalación marca **Add Python to PATH**.
2. Abre VS Code y selecciona **File > Open Folder**. Elige esta carpeta `Sistema_Inventarios`.
3. Instala la extensión oficial **Python** de Microsoft si VS Code la solicita.
4. Abre una terminal integrada (`Ctrl` + `` ` ``) y ejecuta:

```powershell
python main.py
```

Al ejecutarse por primera vez se crea automáticamente el archivo `inventario.db`. Ese archivo es la base de datos SQLite: no hay servidor, usuario ni contraseña que configurar.

Para correr pruebas:

```powershell
python -m unittest discover -s tests -v
```

## Cómo se relacionan los patrones con el diagrama

**State:** `Equipo` contiene un `estado_ciclo`. Cuando se llama `asignar`, `devolver_a_bodega` o `devolver_a_proveedor`, el equipo delega la decisión al objeto estado. `EnBodegaState` permite asignar o devolver a proveedor; `AsignadoState` permite solamente devolver a bodega; y `DevueltoProveedorState` no permite operaciones. Por eso no se puede asignar dos veces ni devolver al proveedor un equipo que aún tiene un empleado asignado.

**Factory Method:** el servicio no escribe `Equipo(...)` o `InsumoConsumible(...)` por todas partes. Usa `EquipoFactory` o `InsumoFactory` según el tipo. Agregar un tercer tipo de artículo consiste en crear su clase y fábrica, y registrarla en `factories`; las clases existentes no cambian.

**Repository:** el servicio depende de contratos (`InventarioRepository`, etc.), no de SQLite. Por eso las pruebas usan repositorios en memoria y la app real usa los repositorios SQLite, sin cambiar el servicio ni la interfaz.

## Interfaz por secciones

Equipos, Consumibles y Empleados tienen tablas con búsqueda y acciones propias. Las vistas reutilizan una clase abstracta de gestión de tablas y especializan la consulta y presentación de cada tipo. La creación de registros y la modificación de empleados se realizan en ventanas independientes.

La busqueda de equipos incluye el estado de su ciclo. Un empleado puede tener cero o varios equipos asignados y no se puede inactivar mientras tenga alguno asignado.

## Flujo de un equipo

1. La UI llama `service.ingresar_item("equipo", datos)`.
2. La fábrica crea el equipo con estado inicial **En Bodega**.
3. El repositorio lo guarda en SQLite y el servicio registra un movimiento **INGRESO**.
4. Para asignarlo, el servicio valida empleado y estado; el estado cambia a **Asignado** y se guarda otro movimiento.
5. El empleado lo devuelve a bodega; se modifica su estado físico y vuelve a **En Bodega**.
6. Solo desde bodega se permite devolverlo al proveedor. Este estado es final, pero el registro y su historial se conservan.

## Validaciones incluidas

- Identificador UUID automático.
- Código/serial único para equipos que no han sido devueltos al proveedor.
- Campos esenciales para equipos e insumos.
- Empleado existente y activo para una asignación.
- Estados físicos limitados a Bueno, Regular o Malo.
- No asignar dos veces, no devolver a proveedor desde Asignado y no operar un equipo devuelto al proveedor.
- No retirar más insumos de los disponibles.
