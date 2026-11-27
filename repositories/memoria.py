from repositories.interfaces import InventarioRepository, EmpleadoRepository, MovimientoRepository

class InventarioRepositoryEnMemoria(InventarioRepository):
    def __init__(self): self.items = {}
    def guardar(self, item): self.items[item.id] = item
    def actualizar(self, item): self.items[item.id] = item
    def buscar_por_id(self, item_id): return self.items.get(item_id)
    def buscar_general(self, termino):
        t = termino.lower()
        return [x for x in self.items.values() if t in str(vars(x)).lower()]
    def listar(self): return list(self.items.values())

class EmpleadoRepositoryEnMemoria(EmpleadoRepository):
    def __init__(self): self.empleados = {}
    def guardar(self, empleado): self.empleados[empleado.id] = empleado
    def buscar_por_id(self, empleado_id): return self.empleados.get(empleado_id)
    def listar_activos(self): return [e for e in self.empleados.values() if e.activo]
    def listar(self): return list(self.empleados.values())

class MovimientoRepositoryEnMemoria(MovimientoRepository):
    def __init__(self): self.movimientos = []
    def registrar(self, movimiento): self.movimientos.append(movimiento)
    def obtener_historial(self, item_id): return [m for m in self.movimientos if m.item_id == item_id]
