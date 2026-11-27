import json, sqlite3
from contextlib import contextmanager
from models.equipo import Equipo
from models.insumo_consumible import InsumoConsumible
from models.empleado import Empleado
from models.movimiento_historial import MovimientoHistorial
from states.estado_ciclo_equipo import EnBodegaState, AsignadoState, DevueltoProveedorState

ESTADOS = {"En Bodega": EnBodegaState, "Asignado": AsignadoState, "Devuelto a proveedor": DevueltoProveedorState}

class SQLiteBase:
    def __init__(self, db_path="inventario.db"):
        self.db_path = db_path
        with self._con() as c:
            c.executescript('''CREATE TABLE IF NOT EXISTS items(id TEXT PRIMARY KEY, tipo TEXT, codigo TEXT, nombre TEXT, fecha TEXT, fisico TEXT, observacion TEXT, especificaciones TEXT, ubicacion TEXT, empleado_id TEXT, ciclo TEXT, cantidad INTEGER, unidad TEXT);
            CREATE TABLE IF NOT EXISTS empleados(id TEXT PRIMARY KEY,nombre TEXT,cargo TEXT,activo INTEGER);
            CREATE TABLE IF NOT EXISTS movimientos(id TEXT PRIMARY KEY,item_id TEXT,tipo TEXT,anterior TEXT,nuevo TEXT,fisico TEXT,observacion TEXT,fecha TEXT,empleado_id TEXT,cantidad INTEGER);''')
            columnas=[x[1] for x in c.execute("PRAGMA table_info(movimientos)")]
            if "cantidad" not in columnas: c.execute("ALTER TABLE movimientos ADD COLUMN cantidad INTEGER")
    @contextmanager
    def _con(self):
        connection = sqlite3.connect(self.db_path)
        try:
            with connection:
                yield connection
        finally:
            connection.close()

class SQLiteInventarioRepository(SQLiteBase):
    def _fila_item(self, x):
        base = (x.id, x.codigo, x.nombre, x.fecha_ingreso, x.estado_fisico, x.observacion, json.dumps(x.especificaciones))
        if isinstance(x, Equipo): return (base[0], "equipo", *base[1:], x.ubicacion, x.empleado_asignado_id, x.estado_ciclo_nombre, None, None)
        return (base[0], "insumo", *base[1:], None, None, None, x.cantidad, x.unidad_medida)
    def guardar(self, item):
        if self.buscar_por_id(item.id): raise ValueError("El ítem ya existe.")
        if isinstance(item, Equipo):
            with self._con() as c:
                repetido=c.execute("SELECT 1 FROM items WHERE codigo=? AND tipo='equipo' AND ciclo<>'Devuelto a proveedor'",(item.codigo,)).fetchone()
                if repetido: raise ValueError("El serial/código ya existe en un equipo activo.")
        with self._con() as c: c.execute("INSERT INTO items VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", self._fila_item(item))
    def actualizar(self,item):
        fila=self._fila_item(item)
        parametros=(fila[1],fila[2],fila[3],fila[4],fila[5],fila[6],fila[7],fila[8],fila[9],fila[10],fila[11],fila[12],item.id)
        with self._con() as c: c.execute("UPDATE items SET tipo=?,codigo=?,nombre=?,fecha=?,fisico=?,observacion=?,especificaciones=?,ubicacion=?,empleado_id=?,ciclo=?,cantidad=?,unidad=? WHERE id=?", parametros)
    def buscar_por_id(self,item_id):
        with self._con() as c: r=c.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone()
        if not r:return None
        d=dict(zip(["id","tipo","codigo","nombre","fecha","fisico","observacion","especificaciones","ubicacion","empleado_id","ciclo","cantidad","unidad"],r))
        common=dict(id=d["id"],codigo=d["codigo"],nombre=d["nombre"],fecha_ingreso=d["fecha"],estado_fisico=d["fisico"],observacion=d["observacion"],especificaciones=json.loads(d["especificaciones"] or "{}"))
        return Equipo(**common,ubicacion=d["ubicacion"] or "",empleado_asignado_id=d["empleado_id"],estado_ciclo=ESTADOS[d["ciclo"]]()) if d["tipo"]=="equipo" else InsumoConsumible(**common,cantidad=d["cantidad"],unidad_medida=d["unidad"])
    def buscar_general(self,t):
        t=t.lower()
        return [x for x in self.listar() if t in " ".join(map(str,(x.codigo,x.nombre,x.fecha_ingreso,x.estado_fisico,x.observacion,x.especificaciones,getattr(x,"ubicacion",""),getattr(x,"empleado_asignado_id","") or ""))).lower()]
    def listar(self):
        with self._con() as c: ids=[r[0] for r in c.execute("SELECT id FROM items")]
        return [self.buscar_por_id(i) for i in ids]

class SQLiteEmpleadoRepository(SQLiteBase):
    def guardar(self,e):
        with self._con() as c:c.execute("INSERT OR REPLACE INTO empleados VALUES(?,?,?,?)",(e.id,e.nombre,e.cargo,e.activo))
    def buscar_por_id(self,i):
        with self._con() as c:r=c.execute("SELECT * FROM empleados WHERE id=?",(i,)).fetchone()
        return Empleado(r[0],r[1],r[2],bool(r[3])) if r else None
    def listar_activos(self):
        with self._con() as c: filas=c.execute("SELECT * FROM empleados WHERE activo=1 ORDER BY nombre").fetchall()
        return [Empleado(r[0],r[1],r[2],bool(r[3])) for r in filas]
    def listar(self):
        with self._con() as c: filas=c.execute("SELECT * FROM empleados ORDER BY nombre").fetchall()
        return [Empleado(r[0],r[1],r[2],bool(r[3])) for r in filas]

class SQLiteMovimientoRepository(SQLiteBase):
    def registrar(self,m):
        with self._con() as c:c.execute("INSERT INTO movimientos VALUES(?,?,?,?,?,?,?,?,?,?)",(m.id,m.item_id,m.tipo_evento,m.estado_anterior,m.estado_nuevo,m.estado_fisico,m.observacion,m.fecha_hora,m.empleado_id,m.cantidad))
    def obtener_historial(self,item_id):
        with self._con() as c:rows=c.execute("SELECT * FROM movimientos WHERE item_id=? ORDER BY fecha",(item_id,)).fetchall()
        return [MovimientoHistorial(item_id=r[1],tipo_evento=r[2],estado_anterior=r[3],estado_nuevo=r[4],estado_fisico=r[5],observacion=r[6],empleado_id=r[8],cantidad=r[9],id=r[0],fecha_hora=r[7]) for r in rows]
