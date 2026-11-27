from abc import ABC, abstractmethod

class InventarioRepository(ABC):
    @abstractmethod
    def guardar(self, item): pass
    @abstractmethod
    def actualizar(self, item): pass
    @abstractmethod
    def buscar_por_id(self, item_id): pass
    @abstractmethod
    def buscar_general(self, termino): pass
    @abstractmethod
    def listar(self): pass

class EmpleadoRepository(ABC):
    @abstractmethod
    def guardar(self, empleado): pass
    @abstractmethod
    def buscar_por_id(self, empleado_id): pass
    @abstractmethod
    def listar_activos(self): pass
    @abstractmethod
    def listar(self): pass

class MovimientoRepository(ABC):
    @abstractmethod
    def registrar(self, movimiento): pass
    @abstractmethod
    def obtener_historial(self, item_id): pass
