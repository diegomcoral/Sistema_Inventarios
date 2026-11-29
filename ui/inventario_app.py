import tkinter as tk
from abc import ABC, abstractmethod
from tkinter import messagebox, ttk

from models.equipo import Equipo
from models.insumo_consumible import InsumoConsumible


class TablaGestionBase(ttk.Frame, ABC):
    """Vista reutilizable para buscar y administrar registros en una tabla."""

    def __init__(
        self,
        parent,
        service,
        columns,
        on_create,
        create_label,
        on_edit=None,
        actions=(),
    ):
        super().__init__(parent, padding=10)
        self.service = service

        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x")
        ttk.Label(toolbar, text="Búsqueda:").pack(side="left")
        self.filtro = ttk.Entry(toolbar, width=36)
        self.filtro.pack(side="left", padx=6)
        self.filtro.bind("<Return>", lambda _event: self.cargar())
        self.filtro.bind("<KeyRelease>", lambda _event: self.cargar())
        ttk.Button(toolbar, text="Limpiar", command=self.limpiar).pack(side="left")
        ttk.Button(toolbar, text=create_label, command=on_create).pack(
            side="right", padx=(4, 0)
        )
        if on_edit:
            ttk.Button(toolbar, text="Editar", command=on_edit).pack(
                side="right", padx=4
            )
        for label, callback in actions:
            ttk.Button(toolbar, text=label, command=callback).pack(
                side="right", padx=4
            )

        names = tuple(column[0] for column in columns)
        table_frame = ttk.Frame(self)
        table_frame.pack(expand=True, fill="both", pady=10)
        self.tabla = ttk.Treeview(
            table_frame, columns=names, show="headings", selectmode="browse"
        )
        for name, label, width in columns:
            self.tabla.heading(name, text=label)
            self.tabla.column(name, width=width, minwidth=80)
        vertical = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tabla.yview
        )
        horizontal = ttk.Scrollbar(
            table_frame, orient="horizontal", command=self.tabla.xview
        )
        self.tabla.configure(
            yscrollcommand=vertical.set, xscrollcommand=horizontal.set
        )
        self.tabla.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

    def cargar(self):
        self.tabla.delete(*self.tabla.get_children())
        for registro in self.consultar(self.filtro.get().strip()):
            self.tabla.insert(
                "",
                "end",
                iid=self.identificador(registro),
                values=self.valores(registro),
            )

    def limpiar(self):
        self.filtro.delete(0, "end")
        self.cargar()

    @abstractmethod
    def consultar(self, filtro):
        raise NotImplementedError

    @abstractmethod
    def valores(self, registro):
        raise NotImplementedError

    @staticmethod
    def identificador(registro):
        return registro.id


class TablaEquipos(TablaGestionBase):
    def consultar(self, filtro):
        return [
            item
            for item in self.service.consultar_general(filtro)
            if isinstance(item, Equipo)
        ]

    def valores(self, equipo):
        empleado, cargo = self.service.datos_empleado(
            equipo.empleado_asignado_id
        ) if equipo.empleado_asignado_id else ("", "")
        return (
            equipo.codigo,
            equipo.nombre,
            equipo.especificaciones.get("detalle", ""),
            equipo.estado_ciclo_nombre,
            equipo.estado_fisico,
            equipo.ubicacion,
            empleado,
            cargo,
        )


class TablaConsumibles(TablaGestionBase):
    def consultar(self, filtro):
        return [
            item
            for item in self.service.consultar_general(filtro)
            if isinstance(item, InsumoConsumible)
        ]

    def valores(self, insumo):
        return (
            insumo.codigo,
            insumo.nombre,
            insumo.especificaciones.get("detalle", ""),
            insumo.estado_fisico,
            insumo.cantidad,
            insumo.unidad_medida,
            insumo.fecha_ingreso,
        )


class TablaEmpleados(TablaGestionBase):
    def consultar(self, filtro):
        return self.service.buscar_empleados(filtro)

    def valores(self, empleado):
        return (
            empleado.id,
            empleado.nombre,
            empleado.cargo,
            "Activo" if empleado.activo else "Inactivo",
        )


class InventarioAppUI(tk.Tk):
    """Ventana principal; delega reglas de negocio al servicio."""

    def __init__(self, service):
        super().__init__()
        self.service = service
        self.title("Sistema de Inventarios - Catastro Multipropósito")
        self.geometry("1120x680")
        ttk.Label(
            self, text="Sistema de Inventarios", font=("Segoe UI", 16, "bold")
        ).pack(anchor="w", padx=14, pady=(12, 0))
        ttk.Label(
            self,
            text="Administra equipos, consumibles y empleados.",
        ).pack(anchor="w", padx=14)

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(expand=True, fill="both", padx=14, pady=12)

        self.equipos = TablaEquipos(
            self.tabs,
            service,
            (
                ("codigo", "Código / serial", 140),
                ("nombre", "Nombre", 140),
                ("especificaciones", "Especificaciones", 220),
                ("ciclo", "Ciclo", 150),
                ("fisico", "Estado físico", 120),
                ("ubicacion", "Ubicación", 140),
                ("empleado", "Empleado asignado", 160),
                ("cargo", "Cargo", 130),
            ),
            on_create=lambda: self.crear_item("equipo"),
            create_label="Crear equipo",
            on_edit=lambda: self.editar_item(self.equipos.tabla, Equipo),
            actions=(
                ("Asignar equipo", self.asignar),
                ("Recibir en bodega", self.recibir),
                ("Devolver a proveedor", self.proveedor),
                ("Ver historial", lambda: self.historial(self.equipos.tabla)),
            ),
        )
        self.tabs.add(self.equipos, text="Equipos")

        self.consumibles = TablaConsumibles(
            self.tabs,
            service,
            (
                ("codigo", "Código", 140),
                ("nombre", "Nombre", 180),
                ("especificaciones", "Especificaciones", 220),
                ("fisico", "Estado físico", 130),
                ("cantidad", "Cantidad", 100),
                ("unidad", "Unidad de medida", 150),
                ("fecha", "Fecha de ingreso", 140),
            ),
            on_create=lambda: self.crear_item("insumo"),
            create_label="Crear consumible",
            on_edit=lambda: self.editar_item(
                self.consumibles.tabla, InsumoConsumible
            ),
            actions=(
                ("Registrar entrada/salida", self.mover_insumo),
                (
                    "Ver historial",
                    lambda: self.historial(self.consumibles.tabla),
                ),
            ),
        )
        self.tabs.add(self.consumibles, text="Consumibles")

        self.empleados = TablaEmpleados(
            self.tabs,
            service,
            (
                ("id", "Identificación", 150),
                ("nombre", "Nombre", 220),
                ("cargo", "Cargo", 180),
                ("estado", "Estado", 120),
            ),
            on_create=self.crear_empleado,
            create_label="Crear empleado",
            on_edit=self.editar_empleado,
        )
        self.tabs.add(self.empleados, text="Empleados")
        self.cargar()

    def cargar(self):
        self.equipos.cargar()
        self.consumibles.cargar()
        self.empleados.cargar()

    def ventana(self, titulo):
        window = tk.Toplevel(self)
        window.title(titulo)
        window.transient(self)
        window.grab_set()
        return window

    @staticmethod
    def campo(window, label, row, value=""):
        ttk.Label(window, text=f"{label}:").grid(
            row=row, column=0, padx=8, pady=7, sticky="w"
        )
        entry = ttk.Entry(window, width=42)
        entry.insert(0, value)
        entry.grid(row=row, column=1, padx=8, pady=7, sticky="w")
        return entry

    def crear_item(self, tipo):
        equipo = tipo == "equipo"
        window = self.ventana("Crear equipo" if equipo else "Crear consumible")
        codigo = self.campo(window, "Código / serial", 0)
        nombre = self.campo(window, "Nombre", 1)
        ubicacion = self.campo(window, "Ubicación", 2) if equipo else None
        cantidad = self.campo(window, "Cantidad inicial", 2) if not equipo else None
        unidad = (
            self.campo(window, "Unidad de medida", 3, "unidad")
            if not equipo
            else None
        )
        especificaciones = self.campo(
            window, "Especificaciones", 3 if equipo else 4
        )

        def guardar():
            try:
                datos = {
                    "codigo": codigo.get().strip(),
                    "nombre": nombre.get().strip(),
                    "especificaciones": {
                        "detalle": especificaciones.get().strip()
                    },
                }
                if equipo:
                    datos["ubicacion"] = ubicacion.get().strip()
                else:
                    datos["cantidad"] = int(cantidad.get() or 0)
                    datos["unidad_medida"] = unidad.get().strip() or "unidad"
                self.service.ingresar_item(tipo, datos)
                window.destroy()
                self.cargar()
                messagebox.showinfo("Correcto", "Elemento registrado.")
            except (ValueError, TypeError) as error:
                self.error(error)

        ttk.Button(window, text="Guardar", command=guardar).grid(
            row=4 if equipo else 5, column=1, padx=8, pady=10, sticky="w"
        )

    def editar_item(self, tabla, tipo):
        try:
            item = self.seleccionado(tabla, tipo)
            window = self.ventana("Editar información")
            nombre = self.campo(window, "Nombre", 0, item.nombre)
            fisico = self.combo_estado(window, 1, item.estado_fisico)
            observacion = self.campo(
                window, "Observación", 2, item.observacion
            )
            ubicacion = (
                self.campo(window, "Ubicación", 3, item.ubicacion)
                if isinstance(item, Equipo)
                else None
            )
            detalle = self.campo(
                window,
                "Especificaciones",
                4 if isinstance(item, Equipo) else 3,
                item.especificaciones.get("detalle", ""),
            )

            def guardar():
                try:
                    datos = {
                        "nombre": nombre.get().strip(),
                        "estado_fisico": fisico.get(),
                        "observacion": observacion.get(),
                        "especificaciones": {"detalle": detalle.get()},
                    }
                    if ubicacion:
                        datos["ubicacion"] = ubicacion.get().strip()
                    self.service.editar_item(item.id, datos)
                    window.destroy()
                    self.cargar()
                except ValueError as error:
                    self.error(error)

            ttk.Button(window, text="Guardar", command=guardar).grid(
                row=5, column=1, padx=8, pady=8, sticky="w"
            )
        except ValueError as error:
            self.error(error)

    def crear_empleado(self):
        window = self.ventana("Crear empleado")
        identificacion = self.campo(window, "Identificación", 0)
        nombre = self.campo(window, "Nombre", 1)
        cargo = self.combo_cargo(window, 2)
        activo = tk.BooleanVar(value=True)
        ttk.Checkbutton(window, text="Empleado activo", variable=activo).grid(
            row=3, column=1, padx=8, pady=7, sticky="w"
        )

        def guardar():
            try:
                self.service.registrar_empleado(
                    identificacion.get().strip(),
                    nombre.get().strip(),
                    cargo.get(),
                    activo.get(),
                )
                window.destroy()
                self.empleados.cargar()
                messagebox.showinfo("Correcto", "Empleado registrado.")
            except ValueError as error:
                self.error(error)

        ttk.Button(window, text="Guardar empleado", command=guardar).grid(
            row=4, column=1, padx=8, pady=10, sticky="w"
        )

    def editar_empleado(self):
        seleccion = self.empleados.tabla.selection()
        if not seleccion:
            self.error(ValueError("Selecciona un empleado en la tabla."))
            return
        empleado = self.service.obtener_empleado(seleccion[0])
        if not empleado:
            self.error(ValueError("Empleado no encontrado."))
            return

        window = self.ventana("Modificar empleado")
        ttk.Label(window, text=f"Identificación: {empleado.id}").grid(
            row=0, column=0, columnspan=2, padx=8, pady=7, sticky="w"
        )
        nombre = self.campo(window, "Nombre", 1, empleado.nombre)
        cargo = self.combo_cargo(window, 2, empleado.cargo)
        activo = tk.BooleanVar(value=empleado.activo)
        ttk.Checkbutton(window, text="Empleado activo", variable=activo).grid(
            row=3, column=1, padx=8, pady=7, sticky="w"
        )

        def guardar():
            try:
                self.service.actualizar_empleado(
                    empleado.id, nombre.get().strip(), cargo.get(), activo.get()
                )
                window.destroy()
                self.empleados.cargar()
            except ValueError as error:
                self.error(error)

        ttk.Button(window, text="Guardar cambios", command=guardar).grid(
            row=4, column=1, padx=8, pady=10, sticky="w"
        )

    @staticmethod
    def combo_cargo(window, row, value=""):
        cargos = (
            "Auxiliar",
            "Analista I",
            "Analista II",
            "Profesional I",
            "Profesional II",
            "Gestor I",
            "Gestor II",
            "Lider I",
            "Lider II",
        )
        ttk.Label(window, text="Cargo:").grid(
            row=row, column=0, padx=8, pady=7, sticky="w"
        )
        combo = ttk.Combobox(
            window, values=cargos, state="readonly", width=39
        )
        combo.set(value)
        combo.grid(row=row, column=1, padx=8, pady=7, sticky="w")
        return combo

    def seleccionado(self, tabla, tipo=None):
        seleccion = tabla.selection()
        if not seleccion:
            raise ValueError("Selecciona un elemento en la tabla.")
        item = self.service.obtener_item(seleccion[0])
        if tipo and not isinstance(item, tipo):
            raise ValueError("El elemento seleccionado no corresponde a esta tabla.")
        return item

    def asignar(self):
        try:
            equipo = self.seleccionado(self.equipos.tabla, Equipo)
            window = self.ventana("Asignar equipo")
            opciones = [
                f"{empleado.id} - {empleado.nombre}"
                for empleado in self.service.listar_empleados_activos()
            ]
            ttk.Label(window, text="Empleado:").grid(
                row=0, column=0, padx=8, pady=7, sticky="w"
            )
            empleado = ttk.Combobox(
                window, values=opciones, state="readonly", width=39
            )
            empleado.grid(row=0, column=1, padx=8, pady=7)
            observacion = self.campo(window, "Observación", 1)

            def guardar():
                try:
                    if not empleado.get():
                        raise ValueError("Selecciona un empleado activo.")
                    self.service.asignar_equipo(
                        equipo.id,
                        empleado.get().split(" - ", 1)[0],
                        observacion.get(),
                    )
                    window.destroy()
                    self.cargar()
                except ValueError as error:
                    self.error(error)

            ttk.Button(window, text="Asignar", command=guardar).grid(
                row=2, column=1, padx=8, pady=8, sticky="w"
            )
        except ValueError as error:
            self.error(error)

    def recibir(self):
        self.operar_equipo("Recibir en bodega", True)

    def proveedor(self):
        self.operar_equipo("Devolver a proveedor", False)

    def operar_equipo(self, titulo, bodega):
        try:
            equipo = self.seleccionado(self.equipos.tabla, Equipo)
            window = self.ventana(titulo)
            estado = self.combo_estado(window, 0, equipo.estado_fisico)
            observacion = self.campo(window, "Observación", 1)

            def guardar():
                try:
                    if bodega:
                        self.service.devolver_a_bodega(
                            equipo.id, estado.get(), observacion.get()
                        )
                    else:
                        self.service.devolver_a_proveedor(
                            equipo.id, observacion.get()
                        )
                    window.destroy()
                    self.cargar()
                except ValueError as error:
                    self.error(error)

            ttk.Button(window, text="Confirmar", command=guardar).grid(
                row=2, column=1, padx=8, pady=8, sticky="w"
            )
        except ValueError as error:
            self.error(error)

    def mover_insumo(self):
        try:
            insumo = self.seleccionado(
                self.consumibles.tabla, InsumoConsumible
            )
            window = self.ventana("Entrada o salida de consumible")
            tipo = tk.StringVar(value="entrada")
            ttk.Radiobutton(
                window, text="Entrada", variable=tipo, value="entrada"
            ).grid(row=0, column=1, sticky="w")
            ttk.Radiobutton(
                window, text="Salida", variable=tipo, value="salida"
            ).grid(row=0, column=2, sticky="w")
            cantidad = self.campo(window, "Cantidad", 1)
            observacion = self.campo(window, "Observación", 2)

            def guardar():
                try:
                    cantidad_valor = int(cantidad.get())
                    if tipo.get() == "entrada":
                        self.service.registrar_ingreso_insumo(
                            insumo.id, cantidad_valor, observacion.get()
                        )
                    else:
                        self.service.registrar_salida_insumo(
                            insumo.id, cantidad_valor, observacion.get()
                        )
                    window.destroy()
                    self.cargar()
                except (ValueError, TypeError) as error:
                    self.error(error)

            ttk.Button(window, text="Registrar", command=guardar).grid(
                row=3, column=1, padx=8, pady=8, sticky="w"
            )
        except ValueError as error:
            self.error(error)

    def historial(self, tabla):
        try:
            item = self.seleccionado(tabla)
            window = self.ventana("Historial de movimientos")
            window.geometry("760x320")
            columns = ("fecha", "evento", "antes", "despues", "observacion")
            tree = ttk.Treeview(window, columns=columns, show="headings")
            labels = ("Fecha", "Evento", "Antes", "Después", "Observación")
            for column, label in zip(columns, labels):
                tree.heading(column, text=label)
                tree.column(column, width=145)
            tree.pack(expand=True, fill="both", padx=8, pady=8)
            for movimiento in self.service.obtener_historial(item.id):
                tree.insert(
                    "",
                    "end",
                    values=(
                        movimiento.fecha_hora,
                        movimiento.tipo_evento,
                        movimiento.estado_anterior,
                        movimiento.estado_nuevo,
                        movimiento.observacion,
                    ),
                )
        except ValueError as error:
            self.error(error)

    @staticmethod
    def combo_estado(window, row, value):
        ttk.Label(window, text="Estado físico:").grid(
            row=row, column=0, padx=8, pady=7, sticky="w"
        )
        combo = ttk.Combobox(
            window, values=("Bueno", "Regular", "Malo"), state="readonly", width=39
        )
        combo.set(value)
        combo.grid(row=row, column=1, padx=8, pady=7, sticky="w")
        return combo

    @staticmethod
    def error(error):
        messagebox.showerror("Validación", str(error))
