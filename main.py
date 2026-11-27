from repositories.sqlite_repositories import SQLiteInventarioRepository, SQLiteEmpleadoRepository, SQLiteMovimientoRepository
from services.inventario_service import InventarioService
from ui.inventario_app import InventarioAppUI

if __name__ == "__main__":
    db="inventario.db"
    service=InventarioService(SQLiteInventarioRepository(db),SQLiteEmpleadoRepository(db),SQLiteMovimientoRepository(db))
    InventarioAppUI(service).mainloop()
