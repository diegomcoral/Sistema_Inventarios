from abc import ABC


class EstadoCicloEquipo(ABC):
    """Estado base. Las operaciones no permitidas fallan de forma explícita."""
    def nombre(self):
        raise NotImplementedError

    def asignar(self, equipo, empleado, observacion):
        raise ValueError(f"No se puede asignar un equipo {self.nombre()}.")

    def devolver_a_bodega(self, equipo, estado_fisico, observacion):
        raise ValueError(f"No se puede devolver a bodega un equipo {self.nombre()}.")

    def devolver_a_proveedor(self, equipo, observacion):
        raise ValueError(f"No se puede devolver al proveedor un equipo {self.nombre()}.")


class EnBodegaState(EstadoCicloEquipo):
    def nombre(self): return "En Bodega"

    def asignar(self, equipo, empleado, observacion):
        equipo.empleado_asignado_id = empleado.id
        equipo.observacion = observacion
        equipo._cambiar_estado(AsignadoState())

    def devolver_a_proveedor(self, equipo, observacion):
        equipo.observacion = observacion
        equipo._cambiar_estado(DevueltoProveedorState())


class AsignadoState(EstadoCicloEquipo):
    def nombre(self): return "Asignado"

    def devolver_a_bodega(self, equipo, estado_fisico, observacion):
        equipo.empleado_asignado_id = None
        equipo.actualizar_estado_fisico(estado_fisico, observacion)
        equipo._cambiar_estado(EnBodegaState())


class DevueltoProveedorState(EstadoCicloEquipo):
    def nombre(self): return "Devuelto a proveedor"
