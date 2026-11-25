from dataclasses import dataclass, field
from datetime import date
from uuid import uuid4


@dataclass
class ItemInventario:
    codigo: str
    nombre: str
    fecha_ingreso: str = field(default_factory=lambda: date.today().isoformat())
    estado_fisico: str = "Bueno"
    observacion: str = ""
    especificaciones: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))

    def editar_informacion(self, datos):
        for campo in ("codigo", "nombre", "fecha_ingreso", "estado_fisico", "observacion"):
            if campo in datos:
                setattr(self, campo, datos[campo])
        if "especificaciones" in datos:
            self.especificaciones = datos["especificaciones"]

    def actualizar_estado_fisico(self, estado, observacion):
        if estado not in ("Bueno", "Regular", "Malo"):
            raise ValueError("El estado físico debe ser Bueno, Regular o Malo.")
        self.estado_fisico, self.observacion = estado, observacion
