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
        self._validar_codigo_unico(item)
        self.inv_repo.guardar(item)
        self._mov(item, "INGRESO", "", getattr(item, "estado_ciclo_nombre", "Disponible"), item.observacion)
        return item

    def registrar_empleado(self, empleado_id, nombre, cargo, activo=True):
        cargos=("Auxiliar","Analista I","Analista II","Profesional I","Profesional II","Gestor I","Gestor II","Lider I","Lider II")
        if not isinstance(empleado_id,str) or not empleado_id.isdigit() or not 5 <= len(empleado_id) <= 10:
            raise ValueError("La identificación debe tener solo números, entre 5 y 10 dígitos.")
        if not nombre or not all(c.isalpha() or c.isspace() for c in nombre):
            raise ValueError("El nombre solo permite letras y espacios.")
        if cargo not in cargos: raise ValueError("Selecciona un cargo válido de la lista.")
        empleado = Empleado(empleado_id, nombre, cargo, activo)
        self.emp_repo.guardar(empleado)
        return empleado

    def actualizar_empleado(self, empleado_id, nombre, cargo, activo):
        actual=self.emp_repo.buscar_por_id(empleado_id)
        if not actual: raise ValueError("Empleado no encontrado.")
        if not activo and any(isinstance(x,Equipo) and x.empleado_asignado_id == empleado_id for x in self.inv_repo.listar()):
            raise ValueError("No se puede inactivar: el empleado tiene un equipo asignado.")
        return self.registrar_empleado(empleado_id,nombre,cargo,activo)

    def editar_item(self, item_id, datos):
        item=self._item(item_id)
        if isinstance(item, Equipo) and item.estado_ciclo_nombre == "Devuelto a proveedor":
            raise ValueError("No se puede editar: el ciclo del equipo terminó.")
        if "codigo" in datos: raise ValueError("El código/serial no se puede editar.")
        item.editar_informacion(datos); self.inv_repo.actualizar(item); return item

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
        item=self._item(item_id); item.registrar_ingreso(cantidad,obs); self.inv_repo.actualizar(item); self._mov(item,"INGRESO_INSUMO","","",obs,cantidad=cantidad)
    def registrar_salida_insumo(self,item_id,cantidad,obs=""):
        item=self._item(item_id); item.registrar_salida(cantidad,obs); self.inv_repo.actualizar(item); self._mov(item,"SALIDA_INSUMO","","",obs,cantidad=-cantidad)
    def consultar_general(self,filtro=""):
        if not filtro: return self.inv_repo.listar()
        texto=filtro.lower()
        encontrados=[]
        for item in self.inv_repo.listar():
            empleado=""
            if isinstance(item,Equipo) and item.empleado_asignado_id:
                emp=self.emp_repo.buscar_por_id(item.empleado_asignado_id)
                empleado=emp.nombre if emp else ""
            campos=(item.codigo,item.nombre,item.fecha_ingreso,item.estado_fisico,item.observacion,str(item.especificaciones),getattr(item,"ubicacion",""),getattr(item,"estado_ciclo_nombre",""),empleado)
            if texto in " ".join(map(str,campos)).lower(): encontrados.append(item)
        return encontrados
    def obtener_item(self, item_id): return self._item(item_id)
    def listar_empleados_activos(self): return self.emp_repo.listar_activos()
    def listar_empleados(self): return self.emp_repo.listar()
    def obtener_empleado(self, empleado_id): return self.emp_repo.buscar_por_id(empleado_id)
    def buscar_empleados(self, filtro=""):
        texto=filtro.lower()
        return [e for e in self.emp_repo.listar() if texto in f"{e.id} {e.nombre} {e.cargo} {'activo' if e.activo else 'inactivo'}".lower()]
    def datos_empleado(self, empleado_id):
        empleado=self.emp_repo.buscar_por_id(empleado_id)
        return (empleado.nombre, empleado.cargo) if empleado else ("", "")
    def obtener_historial(self,item_id): return self.mov_repo.obtener_historial(item_id)
    def _item(self,id):
        item=self.inv_repo.buscar_por_id(id)
        if not item: raise ValueError("Ítem no encontrado.")
        return item
    def _equipo(self,id):
        item=self._item(id)
        if not isinstance(item,Equipo): raise ValueError("El ítem indicado no es un equipo.")
        return item
    def _validar_codigo_unico(self,item,excluir_id=None):
        if isinstance(item,Equipo):
            for otro in self.inv_repo.listar():
                if otro.id != excluir_id and isinstance(otro,Equipo) and otro.codigo == item.codigo and otro.estado_ciclo_nombre != "Devuelto a proveedor":
                    raise ValueError("El serial/código ya existe en un equipo activo.")
    def _mov(self,item,tipo,anterior,nuevo,obs,empleado_id=None,cantidad=None):
        self.mov_repo.registrar(MovimientoHistorial(item.id,tipo,anterior,nuevo,item.estado_fisico,obs,empleado_id,cantidad=cantidad))
