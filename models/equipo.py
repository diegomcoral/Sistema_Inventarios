from dataclasses import dataclass, field
from models.item_inventario import ItemInventario
from states.estado_ciclo_equipo import EnBodegaState


@dataclass
class Equipo(ItemInventario):
    ubicacion: str = ""
    empleado_asignado_id: str | None = None
    estado_ciclo: object = field(default_factory=EnBodegaState, repr=False)

    def _cambiar_estado(self, nuevo): self.estado_ciclo = nuevo
    @property
    def estado_ciclo_nombre(self): return self.estado_ciclo.nombre()
    def asignar(self, empleado, observacion=""): self.estado_ciclo.asignar(self, empleado, observacion)
    def devolver_a_bodega(self, estado_fisico, observacion=""): self.estado_ciclo.devolver_a_bodega(self, estado_fisico, observacion)
    def devolver_a_proveedor(self, observacion=""): self.estado_ciclo.devolver_a_proveedor(self, observacion)
