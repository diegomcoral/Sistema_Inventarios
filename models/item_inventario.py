from datetime import date
from uuid import uuid4
ESTADOS_FISICOS=("Bueno","Regular","Malo")
class ItemInventario:
    """Encapsula sus datos; solo métodos validados los modifican."""
    def __init__(self,codigo,nombre,fecha_ingreso=None,estado_fisico="Bueno",observacion="",especificaciones=None,id=None,**extra):
        if extra: raise ValueError("Datos no reconocidos: "+", ".join(extra))
        self._id=id or str(uuid4())
        self._codigo=self._texto(codigo,"código")
        self._nombre=self._texto(nombre,"nombre")
        self._fecha_ingreso=self._fecha(fecha_ingreso or date.today().isoformat())
        self._estado_fisico=self._estado(estado_fisico)
        self._observacion=str(observacion)
        self._especificaciones=dict(especificaciones or {})
    @staticmethod
    def _texto(v,c):
        if not isinstance(v,str) or not v.strip():
            raise ValueError(f"{c.capitalize()} es obligatorio.")
        return v.strip()
    @staticmethod
    def _fecha(v):
        try:
            return date.fromisoformat(v).isoformat()
        except (TypeError,ValueError):
            raise ValueError("Fecha debe tener formato AAAA-MM-DD.")
    @staticmethod
    def _estado(v):
        if v not in ESTADOS_FISICOS:
            raise ValueError("Estado físico debe ser Bueno, Regular o Malo.")
        return v
    @property
    def id(self):return self._id
    @property
    def codigo(self):return self._codigo
    @property
    def nombre(self):return self._nombre
    @property
    def fecha_ingreso(self):return self._fecha_ingreso
    @property
    def estado_fisico(self):return self._estado_fisico
    @property
    def observacion(self):return self._observacion
    @property
    def especificaciones(self):return dict(self._especificaciones)
    def editar_informacion(self,d):
        permitidos={"nombre","fecha_ingreso","estado_fisico","observacion","especificaciones"}
        malos=set(d)-permitidos
        if malos:
            raise ValueError("No se permite editar: "+", ".join(sorted(malos)))
        if "nombre" in d:
            self._nombre=self._texto(d["nombre"],"nombre")
        if "fecha_ingreso" in d:
            self._fecha_ingreso=self._fecha(d["fecha_ingreso"])
        if "estado_fisico" in d:
            self._estado_fisico=self._estado(d["estado_fisico"])
        if "observacion" in d:
            self._observacion=str(d["observacion"])
        if "especificaciones" in d:
            if not isinstance(d["especificaciones"],dict):raise ValueError("Especificaciones debe ser diccionario.")
            self._especificaciones=dict(d["especificaciones"])
    def actualizar_estado_fisico(self,e,o):
        self._estado_fisico=self._estado(e)
        self._observacion=str(o)
