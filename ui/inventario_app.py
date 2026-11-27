import tkinter as tk
from tkinter import ttk, messagebox


class InventarioAppUI(tk.Tk):
    """Ventana principal; usa el servicio, nunca SQLite directamente."""
    def __init__(self, service):
        super().__init__()
        self.service = service
        self.title("Sistema de Inventarios - Catastro Multipropósito")
        self.geometry("1050x620")
        ttk.Label(self, text="Sistema de Inventarios", font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=14, pady=(12,0))
        ttk.Label(self, text="Crea elementos, registra empleados y controla el ciclo de los equipos.").pack(anchor="w", padx=14)
        self.tabs=ttk.Notebook(self); self.tabs.pack(expand=True, fill="both", padx=14, pady=12)
        self._crear_inventario(); self._crear_elemento(); self._crear_empleado(); self.cargar(); self.cargar_empleados()

    def _crear_inventario(self):
        p=ttk.Frame(self.tabs,padding=10); self.tabs.add(p,text="Inventario")
        top=ttk.Frame(p); top.pack(fill="x")
        ttk.Label(top,text="Búsqueda general:").pack(side="left")
        self.filtro=ttk.Entry(top,width=36); self.filtro.pack(side="left",padx=6); self.filtro.bind("<Return>",lambda e:self.cargar())
        ttk.Button(top,text="Buscar",command=self.cargar).pack(side="left")
        ttk.Button(top,text="Limpiar",command=lambda:(self.filtro.delete(0,"end"),self.cargar())).pack(side="left",padx=4)
        cols=("tipo","codigo","nombre","ciclo","fisico","ubicacion_cantidad","empleado","cargo")
        self.tabla=ttk.Treeview(p,columns=cols,show="headings",selectmode="browse")
        labels=("Tipo","Código / serial","Nombre","Ciclo","Estado físico","Ubicación / cantidad","Empleado","Cargo")
        for c,l in zip(cols,labels): self.tabla.heading(c,text=l); self.tabla.column(c,width=140)
        self.tabla.pack(expand=True,fill="both",pady=10)
        actions=ttk.LabelFrame(p,text="Acciones sobre el elemento seleccionado",padding=8); actions.pack(fill="x")
        for texto,accion in (("Editar",self.editar), ("Asignar equipo",self.asignar), ("Recibir en bodega",self.recibir), ("Devolver a proveedor",self.proveedor), ("Mover insumo",self.mover_insumo), ("Ver historial",self.historial)):
            ttk.Button(actions,text=texto,command=accion).pack(side="left",padx=3)

    def _crear_elemento(self):
        p=ttk.Frame(self.tabs,padding=18); self.tabs.add(p,text="Crear elemento")
        self.tipo=tk.StringVar(value="equipo")
        ttk.Radiobutton(p,text="Equipo",variable=self.tipo,value="equipo",command=self._alternar).grid(row=0,column=0,sticky="w")
        ttk.Radiobutton(p,text="Insumo consumible",variable=self.tipo,value="insumo",command=self._alternar).grid(row=0,column=1,sticky="w")
        self.entradas={}
        for r,n in enumerate(("Código / serial","Nombre","Ubicación","Cantidad inicial","Unidad de medida","Especificaciones"),1):
            ttk.Label(p,text=n+":").grid(row=r,column=0,sticky="w",pady=5); e=ttk.Entry(p,width=55); e.grid(row=r,column=1,sticky="w",pady=5); self.entradas[n]=e
        ttk.Button(p,text="Guardar elemento",command=self.guardar_item).grid(row=8,column=1,sticky="w",pady=12)
        self._alternar()

    def _crear_empleado(self):
        p=ttk.Frame(self.tabs,padding=18); self.tabs.add(p,text="Registrar empleado")
        self.emp={}
        ttk.Label(p,text="Identificación:").grid(row=0,column=0,sticky="w",pady=6)
        solo_numeros=self.register(lambda valor: valor.isdigit() or valor == "")
        e=ttk.Entry(p,width=45,validate="key",validatecommand=(solo_numeros,"%P"));e.grid(row=0,column=1,sticky="w",pady=6);self.emp["Identificación"]=e
        ttk.Label(p,text="Solo números, sin puntos ni comas (5 a 10 dígitos).",foreground="#555555").grid(row=1,column=1,sticky="w")
        ttk.Label(p,text="Nombre:").grid(row=2,column=0,sticky="w",pady=6)
        solo_letras=self.register(lambda valor: all(c.isalpha() or c.isspace() for c in valor))
        e=ttk.Entry(p,width=45,validate="key",validatecommand=(solo_letras,"%P"));e.grid(row=2,column=1,sticky="w",pady=6);self.emp["Nombre"]=e
        ttk.Label(p,text="Cargo:").grid(row=3,column=0,sticky="w",pady=6)
        cargos=("Auxiliar","Analista I","Analista II","Profesional I","Profesional II","Gestor I","Gestor II","Lider I","Lider II")
        e=ttk.Combobox(p,values=cargos,state="readonly",width=42);e.grid(row=3,column=1,sticky="w",pady=6);self.emp["Cargo"]=e
        self.activo=tk.BooleanVar(value=True); ttk.Checkbutton(p,text="Empleado activo",variable=self.activo).grid(row=4,column=1,sticky="w")
        ttk.Button(p,text="Guardar empleado",command=self.guardar_empleado).grid(row=5,column=1,sticky="w",pady=12)
        cuadro=ttk.LabelFrame(p,text="Empleados registrados",padding=8);cuadro.grid(row=0,column=2,rowspan=7,padx=(35,0),sticky="nsew")
        self.tabla_empleados=ttk.Treeview(cuadro,columns=("id","nombre","cargo","estado"),show="headings",height=12)
        for c,t in zip(self.tabla_empleados["columns"],("Identificación","Nombre","Cargo","Estado")):
            self.tabla_empleados.heading(c,text=t);self.tabla_empleados.column(c,width=125)
        self.tabla_empleados.pack(fill="both",expand=True)

    def _alternar(self):
        equipo=self.tipo.get()=="equipo"
        self.entradas["Ubicación"].configure(state="normal" if equipo else "disabled")
        for n in ("Cantidad inicial","Unidad de medida"): self.entradas[n].configure(state="disabled" if equipo else "normal")

    def guardar_item(self):
        try:
            d={"codigo":self.entradas["Código / serial"].get().strip(),"nombre":self.entradas["Nombre"].get().strip(),"especificaciones":{"detalle":self.entradas["Especificaciones"].get().strip()}}
            if self.tipo.get()=="equipo": d["ubicacion"]=self.entradas["Ubicación"].get().strip()
            else: d.update(cantidad=int(self.entradas["Cantidad inicial"].get() or 0),unidad_medida=self.entradas["Unidad de medida"].get().strip() or "unidad")
            self.service.ingresar_item(self.tipo.get(),d)
            for e in self.entradas.values(): e.delete(0,"end")
            self.cargar(); self.tabs.select(0); messagebox.showinfo("Correcto","Elemento registrado.")
        except (ValueError,TypeError) as e: self.error(e)

    def guardar_empleado(self):
        try:
            self.service.registrar_empleado(self.emp["Identificación"].get().strip(),self.emp["Nombre"].get().strip(),self.emp["Cargo"].get().strip(),self.activo.get())
            for e in self.emp.values(): e.delete(0,"end")
            self.cargar_empleados();messagebox.showinfo("Correcto","Empleado registrado.")
        except ValueError as e: self.error(e)

    def cargar(self):
        if not hasattr(self,"tabla"): return
        self.tabla.delete(*self.tabla.get_children())
        for x in self.service.consultar_general(self.filtro.get().strip()):
            eq=hasattr(x,"estado_ciclo_nombre")
            empleado,cargo=self.service.datos_empleado(x.empleado_asignado_id) if eq and x.empleado_asignado_id else ("","")
            self.tabla.insert("","end",iid=x.id,values=(type(x).__name__,x.codigo,x.nombre,x.estado_ciclo_nombre if eq else "Consumible",x.estado_fisico,x.ubicacion if eq else f"{x.cantidad} {x.unidad_medida}",empleado,cargo))

    def cargar_empleados(self):
        if not hasattr(self,"tabla_empleados"): return
        self.tabla_empleados.delete(*self.tabla_empleados.get_children())
        for empleado in self.service.listar_empleados():
            estado="Activo" if empleado.activo else "Inactivo"
            self.tabla_empleados.insert("","end",values=(empleado.id,empleado.nombre,empleado.cargo,estado))

    def seleccionado(self,equipo=False):
        s=self.tabla.selection()
        if not s: raise ValueError("Selecciona un elemento en la tabla.")
        item=self.service.obtener_item(s[0])
        if equipo and not hasattr(item,"estado_ciclo_nombre"): raise ValueError("Esta acción es solo para equipos.")
        return item
    def ventana(self,titulo):
        w=tk.Toplevel(self); w.title(titulo); w.transient(self); w.grab_set(); return w
    def campo(self,w,n,r,valor=""):
        ttk.Label(w,text=n+":").grid(row=r,column=0,padx=8,pady=7,sticky="w"); e=ttk.Entry(w,width=42); e.insert(0,valor); e.grid(row=r,column=1,padx=8,pady=7); return e

    def editar(self):
        try:
            x=self.seleccionado(); w=self.ventana("Editar información")
            nombre=self.campo(w,"Nombre",0,x.nombre); fisico=self.combo_estado(w,1,x.estado_fisico); obs=self.campo(w,"Observación",2,x.observacion)
            ubicacion=self.campo(w,"Ubicación",3,getattr(x,"ubicacion","")) if hasattr(x,"ubicacion") else None
            especificaciones=self.campo(w,"Especificaciones",4,x.especificaciones.get("detalle", ""))
            def guardar():
                try:
                    datos={"nombre":nombre.get(),"estado_fisico":fisico.get(),"observacion":obs.get(),"especificaciones":{"detalle":especificaciones.get()}}
                    if ubicacion: datos["ubicacion"]=ubicacion.get()
                    self.service.editar_item(x.id,datos); w.destroy(); self.cargar()
                except ValueError as e:self.error(e)
            ttk.Button(w,text="Guardar",command=guardar).grid(row=5,column=1,pady=8,sticky="w")
        except ValueError as e:self.error(e)

    def asignar(self):
        try:
            x=self.seleccionado(True); w=self.ventana("Asignar equipo")
            opciones=[f"{e.id} - {e.nombre}" for e in self.service.listar_empleados_activos()]
            ttk.Label(w,text="Empleado:").grid(row=0,column=0,padx=8,pady=7,sticky="w")
            empleado=ttk.Combobox(w,values=opciones,state="readonly",width=39); empleado.grid(row=0,column=1,padx=8,pady=7)
            obs=self.campo(w,"Observación",1)
            def guardar():
                try:self.service.asignar_equipo(x.id,empleado.get().split(" - ")[0],obs.get());w.destroy();self.cargar()
                except ValueError as e:self.error(e)
            ttk.Button(w,text="Asignar",command=guardar).grid(row=2,column=1,pady=8,sticky="w")
        except ValueError as e:self.error(e)

    def recibir(self): self.operar_equipo("Recibir en bodega",True)
    def proveedor(self): self.operar_equipo("Devolver a proveedor",False)
    def operar_equipo(self,titulo,bodega):
        try:
            x=self.seleccionado(True);w=self.ventana(titulo); fisico=self.combo_estado(w,0,x.estado_fisico);obs=self.campo(w,"Observación",1)
            def guardar():
                try:
                    (self.service.devolver_a_bodega(x.id,fisico.get(),obs.get()) if bodega else self.service.devolver_a_proveedor(x.id,obs.get()))
                    w.destroy();self.cargar()
                except ValueError as e:self.error(e)
            ttk.Button(w,text="Confirmar",command=guardar).grid(row=2,column=1,pady=8,sticky="w")
        except ValueError as e:self.error(e)

    def mover_insumo(self):
        try:
            x=self.seleccionado()
            if hasattr(x,"estado_ciclo_nombre"): raise ValueError("Esta acción es solo para insumos.")
            w=self.ventana("Entrada o salida de insumo"); tipo=tk.StringVar(value="entrada")
            ttk.Radiobutton(w,text="Entrada",variable=tipo,value="entrada").grid(row=0,column=1,sticky="w");ttk.Radiobutton(w,text="Salida",variable=tipo,value="salida").grid(row=0,column=2,sticky="w")
            cant=self.campo(w,"Cantidad",1);obs=self.campo(w,"Observación",2)
            def guardar():
                try:
                    (self.service.registrar_ingreso_insumo(x.id,int(cant.get()),obs.get()) if tipo.get()=="entrada" else self.service.registrar_salida_insumo(x.id,int(cant.get()),obs.get()))
                    w.destroy();self.cargar()
                except ValueError as e:self.error(e)
            ttk.Button(w,text="Registrar",command=guardar).grid(row=3,column=1,pady=8,sticky="w")
        except ValueError as e:self.error(e)

    def historial(self):
        try:
            h=self.service.obtener_historial(self.seleccionado().id);w=self.ventana("Historial de movimientos");w.geometry("720x300")
            t=ttk.Treeview(w,columns=("fecha","evento","antes","después","observación"),show="headings")
            for c in t["columns"]:t.heading(c,text=c.capitalize());t.column(c,width=140)
            t.pack(expand=True,fill="both",padx=8,pady=8)
            for m in h:t.insert("","end",values=(m.fecha_hora,m.tipo_evento,m.estado_anterior,m.estado_nuevo,m.observacion))
        except ValueError as e:self.error(e)
    def error(self,e): messagebox.showerror("Validación",str(e))
    def combo_estado(self,w,fila,valor):
        ttk.Label(w,text="Estado físico:").grid(row=fila,column=0,padx=8,pady=7,sticky="w")
        c=ttk.Combobox(w,values=("Bueno","Regular","Malo"),state="readonly",width=39);c.set(valor);c.grid(row=fila,column=1,padx=8,pady=7);return c
