from models.item_inventario import ItemInventario
class InsumoConsumible(ItemInventario):
    def __init__(self,cantidad=0,unidad_medida="unidad",**datos):
        super().__init__(**datos)
        if not isinstance(cantidad,int) or cantidad<0:raise ValueError("Cantidad inicial debe ser entero no negativo.")
        self._cantidad=cantidad;self._unidad_medida=self._texto(unidad_medida,"unidad de medida")
    @property
    def cantidad(self):return self._cantidad
    @property
    def unidad_medida(self):return self._unidad_medida
    def registrar_ingreso(self,c,o=""):
        if not isinstance(c,int) or c<=0:raise ValueError("Cantidad de ingreso debe ser entero positivo.")
        self._cantidad+=c;self._observacion=str(o)
    def registrar_salida(self,c,o=""):
        if not isinstance(c,int) or c<=0 or c>self._cantidad:raise ValueError("Cantidad de salida inválida.")
        self._cantidad-=c;self._observacion=str(o)
