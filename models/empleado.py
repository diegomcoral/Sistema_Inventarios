from dataclasses import dataclass


@dataclass
class Empleado:
    """Persona que puede recibir equipos del inventario."""
    id: str
    nombre: str
    cargo: str
    activo: bool = True

    def esta_habilitado(self) -> bool:
        return self.activo
