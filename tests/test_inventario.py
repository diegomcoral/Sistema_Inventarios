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

    def test_no_permite_codigo_duplicado_en_memoria(self):
        with self.assertRaises(ValueError):
            self.service.ingresar_item("equipo", {"codigo":"SER-01","nombre":"Otro","ubicacion":"Bodega"})

    def test_no_edita_equipo_devuelto_al_proveedor(self):
        self.service.devolver_a_proveedor(self.equipo.id)
        with self.assertRaises(ValueError): self.service.editar_item(self.equipo.id,{"nombre":"Cambio"})

    def test_edicion_valida_y_codigo_no_editable(self):
        with self.assertRaises(ValueError): self.service.editar_item(self.equipo.id,{"codigo":"NUEVO"})
        with self.assertRaises(ValueError): self.service.editar_item(self.equipo.id,{"estado_fisico":"Roto"})
        with self.assertRaises(ValueError): self.service.editar_item(self.equipo.id,{"nombre":""})

    def test_insumo_guarda_cantidades_en_historial(self):
        insumo=self.service.ingresar_item("insumo",{"codigo":"I-1","nombre":"Pilas","cantidad":5})
        self.service.registrar_ingreso_insumo(insumo.id,3,"Compra")
        self.service.registrar_salida_insumo(insumo.id,2,"Campo")
        self.assertEqual(insumo.cantidad,6)
        self.assertEqual([m.cantidad for m in self.service.obtener_historial(insumo.id)][-2:],[3,-2])

    def test_no_permite_cantidad_inicial_negativa_ni_fecha_invalida(self):
        with self.assertRaises(ValueError): self.service.ingresar_item("insumo",{"codigo":"I-2","nombre":"Cable","cantidad":-1})
        with self.assertRaises(ValueError): self.service.ingresar_item("equipo",{"codigo":"X","nombre":"X","ubicacion":"B","fecha_ingreso":"ayer"})

    def test_reasignacion_despues_de_recibir(self):
        self.emps.guardar(Empleado("e2","Luis","Auxiliar"))
        self.service.asignar_equipo(self.equipo.id,"e1")
        self.service.devolver_a_bodega(self.equipo.id,"Bueno")
        self.service.asignar_equipo(self.equipo.id,"e2")
        self.assertEqual(self.equipo.empleado_asignado_id,"e2")

    def test_busqueda_por_nombre_de_empleado(self):
        self.service.asignar_equipo(self.equipo.id,"e1")
        self.assertEqual([x.id for x in self.service.consultar_general("Ana")],[self.equipo.id])

    def test_busqueda_de_equipo_por_ciclo(self):
        self.service.asignar_equipo(self.equipo.id,"e1")
        self.assertEqual(
            [x.id for x in self.service.consultar_general("Asignado")],
            [self.equipo.id],
        )

    def test_empleado_puede_tener_cero_o_varios_equipos(self):
        self.assertEqual(
            [x.id for x in self.service.consultar_general("") if x.empleado_asignado_id == "e1"],
            [],
        )
        segundo = self.service.ingresar_item(
            "equipo", {"codigo": "SER-02", "nombre": "Nivel", "ubicacion": "Bodega"}
        )
        self.service.asignar_equipo(self.equipo.id, "e1")
        self.service.asignar_equipo(segundo.id, "e1")
        asignados = [
            x for x in self.service.consultar_general("")
            if x.empleado_asignado_id == "e1"
        ]
        self.assertEqual({x.id for x in asignados}, {self.equipo.id, segundo.id})

    def test_no_inactiva_empleado_con_equipo_asignado(self):
        self.service.asignar_equipo(self.equipo.id, "e1")
        with self.assertRaisesRegex(ValueError, "tiene un equipo asignado"):
            self.service.actualizar_empleado("e1", "Ana", "Auxiliar", False)

    def test_inactiva_empleado_sin_equipo_asignado(self):
        self.service.registrar_empleado("12345", "Elena", "Auxiliar")
        empleado = self.service.actualizar_empleado(
            "12345", "Elena", "Auxiliar", False
        )
        self.assertFalse(empleado.activo)

    def test_valida_identificacion_nombre_y_cargo_de_empleado(self):
        with self.assertRaises(ValueError): self.service.registrar_empleado("12.345","Ana","Auxiliar")
        with self.assertRaises(ValueError): self.service.registrar_empleado("12345","Ana2","Auxiliar")
        with self.assertRaises(ValueError): self.service.registrar_empleado("12345","Ana","Director")
        empleado=self.service.registrar_empleado("12345","Ana Maria","Analista I")
        self.assertEqual(empleado.cargo,"Analista I")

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
