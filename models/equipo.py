from models.item_inventario import ItemInventario
from states.estado_ciclo_equipo import EnBodegaState
class Equipo(ItemInventario):
    def __init__(self,ubicacion,empleado_asignado_id=None,estado_ciclo=None,**datos):
        super().__init__(**datos)
        self._ubicacion=self._texto(ubicacion,"ubicación")
        self._empleado_asignado_id=empleado_asignado_id
        self._estado_ciclo=estado_ciclo or EnBodegaState()
    @property
    def ubicacion(self):
        return self._ubicacion
    @property
    def empleado_asignado_id(self):
        return self._empleado_asignado_id
    @property
    def estado_ciclo_nombre(self):
        return self._estado_ciclo.nombre()
    def _asignar_empleado(self,id,o):
        self._empleado_asignado_id=id;self._observacion=str(o)
    def _liberar_empleado(self):
        self._empleado_asignado_id=None
    def _anotar(self,o):
        self._observacion=str(o)
    def _cambiar_estado(self,n):
        self._estado_ciclo=n
    def editar_informacion(self,d):
        d=dict(d);u=d.pop("ubicacion",None)
        super().editar_informacion(d)
        if u is not None:
            self._ubicacion=self._texto(u,"ubicación")
    def asignar(self,e,o=""):
        self._estado_ciclo.asignar(self,e,o)
    def devolver_a_bodega(self,f,o=""):
        self._estado_ciclo.devolver_a_bodega(self,f,o)
    def devolver_a_proveedor(self,o=""):
        self._estado_ciclo.devolver_a_proveedor(self,o)
