from dataclasses import dataclass
from models.item_inventario import ItemInventario


@dataclass
class InsumoConsumible(ItemInventario):
    cantidad: int = 0
    unidad_medida: str = "unidad"

    def registrar_ingreso(self, cantidad, observacion=""):
        if cantidad <= 0: raise ValueError("La cantidad de ingreso debe ser positiva.")
        self.cantidad += cantidad; self.observacion = observacion

    def registrar_salida(self, cantidad, observacion=""):
        if cantidad <= 0 or cantidad > self.cantidad: raise ValueError("Cantidad de salida inválida.")
        self.cantidad -= cantidad; self.observacion = observacion
