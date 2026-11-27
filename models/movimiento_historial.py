from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

@dataclass
class MovimientoHistorial:
    item_id: str
    tipo_evento: str
    estado_anterior: str = ""
    estado_nuevo: str = ""
    estado_fisico: str = ""
    observacion: str = ""
    empleado_id: str | None = None
    cantidad: int | None = None
    id: str = field(default_factory=lambda: str(uuid4()))
    fecha_hora: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
