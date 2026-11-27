import unittest
import os
import tempfile
from repositories.memoria import InventarioRepositoryEnMemoria, EmpleadoRepositoryEnMemoria, MovimientoRepositoryEnMemoria
from repositories.sqlite_repositories import SQLiteInventarioRepository, SQLiteEmpleadoRepository, SQLiteMovimientoRepository
from services.inventario_service import InventarioService
from models.empleado import Empleado

class InventarioTests(unittest.TestCase):
    def setUp(self):
        self.emps=EmpleadoRepositoryEnMemoria(); self.service=InventarioService(InventarioRepositoryEnMemoria(),self.emps,MovimientoRepositoryEnMemoria())
        self.emps.guardar(Empleado("e1","Ana","Topógrafa"))
        self.equipo=self.service.ingresar_item("equipo",{"codigo":"SER-01","nombre":"GPS","ubicacion":"Bodega"})
    def test_nace_en_bodega_y_se_puede_asignar(self):
        self.assertEqual(self.equipo.estado_ciclo_nombre,"En Bodega")
        self.service.asignar_equipo(self.equipo.id,"e1")
        self.assertEqual(self.equipo.estado_ciclo_nombre,"Asignado")
    def test_no_asigna_dos_veces(self):
        self.service.asignar_equipo(self.equipo.id,"e1")
        with self.assertRaises(ValueError): self.service.asignar_equipo(self.equipo.id,"e1")
    def test_no_devuelve_proveedor_si_esta_asignado(self):
        self.service.asignar_equipo(self.equipo.id,"e1")
        with self.assertRaises(ValueError): self.service.devolver_a_proveedor(self.equipo.id)
    def test_devuelto_proveedor_es_final(self):
        self.service.devolver_a_proveedor(self.equipo.id)
        with self.assertRaises(ValueError): self.service.asignar_equipo(self.equipo.id,"e1")

    def test_registra_equipo_en_sqlite(self):
        with tempfile.TemporaryDirectory() as folder:
            db = os.path.join(folder, "inventario.db")
            service = InventarioService(
                SQLiteInventarioRepository(db),
                SQLiteEmpleadoRepository(db),
                SQLiteMovimientoRepository(db),
            )
            equipo = service.ingresar_item(
                "equipo",
                {"codigo": "SER-02", "nombre": "GPS", "ubicacion": "Bodega"},
            )

            guardado = service.obtener_item(equipo.id)
            self.assertEqual(guardado.codigo, "SER-02")
            self.assertEqual(guardado.estado_ciclo_nombre, "En Bodega")

if __name__ == "__main__": unittest.main()
