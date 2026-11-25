from abc import ABC, abstractmethod
from models.equipo import Equipo
from models.insumo_consumible import InsumoConsumible


class ItemFactory(ABC):
    @abstractmethod
    def crear_item(self, datos): pass


class EquipoFactory(ItemFactory):
    def crear_item(self, datos):
        requeridos = ("codigo", "nombre", "ubicacion")
        if any(not datos.get(c) for c in requeridos):
            raise ValueError("Equipo requiere código, nombre y ubicación.")
        return Equipo(**datos)


class InsumoFactory(ItemFactory):
    def crear_item(self, datos):
        if not datos.get("codigo") or not datos.get("nombre"):
            raise ValueError("Insumo requiere código y nombre.")
        return InsumoConsumible(**datos)
