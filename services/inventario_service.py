from models.movimiento_historial import MovimientoHistorial
from models.equipo import Equipo
from models.empleado import Empleado
from factories.item_factory import EquipoFactory, InsumoFactory

class InventarioService:
    """Coordina reglas de negocio; la UI nunca toca SQLite directamente."""
    def __init__(self, inv_repo, emp_repo, mov_repo, factories=None):
        self.inv_repo, self.emp_repo, self.mov_repo = inv_repo, emp_repo, mov_repo
        self.factories = factories or {"equipo": EquipoFactory(), "insumo": InsumoFactory()}

    def ingresar_item(self, tipo, datos):
        if tipo not in self.factories: raise ValueError("Tipo de ítem no soportado.")
        item = self.factories[tipo].crear_item(datos)
        self.inv_repo.guardar(item)
        self._mov(item, "INGRESO", "", getattr(item, "estado_ciclo_nombre", "Disponible"), item.observacion)
        return item

    def registrar_empleado(self, empleado_id, nombre, cargo, activo=True):
        if not empleado_id or not nombre or not cargo:
            raise ValueError("El empleado requiere identificación, nombre y cargo.")
        empleado = Empleado(empleado_id, nombre, cargo, activo)
        self.emp_repo.guardar(empleado)
        return empleado

    def editar_item(self, item_id, datos):
        item=self._item(item_id); item.editar_informacion(datos); self.inv_repo.actualizar(item); return item

    def asignar_equipo(self, equipo_id, empleado_id, observacion=""):
        equipo=self._equipo(equipo_id); emp=self.emp_repo.buscar_por_id(empleado_id)
        if not emp or not emp.esta_habilitado(): raise ValueError("Empleado inexistente o inactivo.")
        anterior=equipo.estado_ciclo_nombre; equipo.asignar(emp, observacion); self.inv_repo.actualizar(equipo)
        self._mov(equipo,"ASIGNADO",anterior,equipo.estado_ciclo_nombre,observacion,emp.id)

    def devolver_a_bodega(self, equipo_id, estado_fisico, observacion=""):
        equipo=self._equipo(equipo_id); anterior=equipo.estado_ciclo_nombre
        equipo.devolver_a_bodega(estado_fisico,observacion); self.inv_repo.actualizar(equipo)
        self._mov(equipo,"DEVUELTO_A_BODEGA",anterior,equipo.estado_ciclo_nombre,observacion)

    def devolver_a_proveedor(self, equipo_id, observacion=""):
        equipo=self._equipo(equipo_id); anterior=equipo.estado_ciclo_nombre
        equipo.devolver_a_proveedor(observacion); self.inv_repo.actualizar(equipo)
        self._mov(equipo,"DEVUELTO_PROVEEDOR",anterior,equipo.estado_ciclo_nombre,observacion)

    def registrar_ingreso_insumo(self,item_id,cantidad,obs=""):
        item=self._item(item_id); item.registrar_ingreso(cantidad,obs); self.inv_repo.actualizar(item); self._mov(item,"INGRESO_INSUMO","","",obs)
    def registrar_salida_insumo(self,item_id,cantidad,obs=""):
        item=self._item(item_id); item.registrar_salida(cantidad,obs); self.inv_repo.actualizar(item); self._mov(item,"SALIDA_INSUMO","","",obs)
    def consultar_general(self,filtro=""): return self.inv_repo.buscar_general(filtro) if filtro else self.inv_repo.listar()
    def obtener_item(self, item_id): return self._item(item_id)
    def obtener_historial(self,item_id): return self.mov_repo.obtener_historial(item_id)
    def _item(self,id):
        item=self.inv_repo.buscar_por_id(id)
        if not item: raise ValueError("Ítem no encontrado.")
        return item
    def _equipo(self,id):
        item=self._item(id)
        if not isinstance(item,Equipo): raise ValueError("El ítem indicado no es un equipo.")
        return item
    def _mov(self,item,tipo,anterior,nuevo,obs,empleado_id=None):
        self.mov_repo.registrar(MovimientoHistorial(item.id,tipo,anterior,nuevo,item.estado_fisico,obs,empleado_id))
