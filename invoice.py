import tkinter as tk
from tkinter import ttk, messagebox
from bson.objectid import ObjectId

class InvoiceCrudFrame(ttk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.db_manager = db_manager
        self.orders_data = {}  # Diccionario para mapear texto mostrado -> ID del pedido
        
        self.create_widgets()
        self.load_invoices()
        self.load_orders_combo()

    def create_widgets(self):
        # --- FRAME DE GENERACIÓN ---
        gen_frame = ttk.LabelFrame(self, text="Generar Factura desde Pedido")
        gen_frame.pack(padx=10, pady=10, fill="x")

        ttk.Label(gen_frame, text="Seleccionar Pedido:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.order_combo = ttk.Combobox(gen_frame, width=50, state="readonly")
        self.order_combo.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ttk.Button(gen_frame, text="Generar Factura", command=self.generate_invoice).grid(row=0, column=2, padx=10, pady=5)
       # ttk.Button(gen_frame, text="Actualizar Lista", command=self.load_orders_combo).grid(row=0, column=3, padx=10, pady=5)
        
        # --- TREEVIEW PRINCIPAL (Lista de Facturas) ---
        self.tree = ttk.Treeview(self, columns=('ID', 'Número', 'Fecha', 'Cliente', 'RFC', 'Total'), show='headings')
        self.tree.heading('ID', text='ID Factura')
        self.tree.column('ID', width=100, stretch=tk.NO)
        self.tree.heading('Número', text='Núm. Factura')
        self.tree.column('Número', width=100)
        self.tree.heading('Fecha', text='Fecha Emisión')
        self.tree.column('Fecha', width=150)
        self.tree.heading('Cliente', text='Cliente')
        self.tree.column('Cliente', width=200)
        self.tree.heading('RFC', text='RFC')
        self.tree.column('RFC', width=120)
        self.tree.heading('Total', text='Total')
        self.tree.column('Total', width=100)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Botones de acción en la lista
        button_frame = ttk.Frame(self)
        button_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(button_frame, text="Ver Detalles", command=self.view_invoice_details).pack(side=tk.LEFT, padx=5)
        #ttk.Button(button_frame, text="Editar Factura", command=self.edit_invoice).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Eliminar Factura", command=self.remove_invoice).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Recargar Lista", command=self.load_invoices).pack(side=tk.RIGHT)

    def load_invoices(self):
        """Carga las facturas en el Treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        invoices = self.db_manager.get_all_invoices()
        
        for i in invoices:
            date_str = i.get('fecha_emision').strftime('%Y-%m-%d %H:%M') if i.get('fecha_emision') else ''
            datos_receptor = i.get('datos_fiscales_cliente', {})
            
            self.tree.insert('', tk.END, 
                             values=(str(i['_id']), 
                                    i['numero_factura'],
                                    date_str,
                                    datos_receptor.get('nombre_receptor', ''),
                                    datos_receptor.get('rfc_receptor', ''),
                                    f"${i['total_facturado']:.2f}"))

    def load_orders_combo(self):
        """Carga los pedidos disponibles en el Combobox."""
        try:
            # Obtener todos los pedidos que no tienen factura
            orders = self.db_manager.get_all_orders()
            order_list = []
            self.orders_data.clear()
            
            for order in orders:
                # Verificar si el pedido ya tiene factura (implementar esta lógica en el manager)
                # Por ahora asumimos que todos los pedidos están disponibles
                order_date = order['fecha_pedido'].strftime('%Y-%m-%d %H:%M')
                display_text = f"Pedido #{str(order['_id'])} - Cliente: {order['cliente_id']} - Fecha: {order_date} - Total: ${order['total_pagado']:.2f}"
                order_list.append(display_text)
                self.orders_data[display_text] = str(order['_id'])
            
            self.order_combo['values'] = order_list
            if order_list:
                self.order_combo.current(0)
            else:
                print("No hay pedidos disponibles para facturar")
                #messagebox.showinfo("Info", "No hay pedidos disponibles para facturar")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar los pedidos: {str(e)}")
    
    def generate_invoice(self):
        """Llama al manager para crear la factura."""
        selected_order = self.order_combo.get()
        if not selected_order or selected_order not in self.orders_data:
            messagebox.showerror("Error", "Por favor, seleccione un pedido válido.")
            return
            
        order_id = self.orders_data[selected_order]
        if not ObjectId.is_valid(order_id):
            messagebox.showerror("Error", "ID de pedido inválido.")
            return
             
        try:
            self.db_manager.generate_invoice_from_order(order_id)
            messagebox.showinfo("Éxito", f"Factura generada exitosamente para el pedido seleccionado.")
            self.load_orders_combo()  # Actualizar lista de pedidos
            self.load_invoices()      # Recargar lista de facturas
        except ValueError as e:
            messagebox.showerror("Error de Negocio", str(e))
        except Exception as e:
            messagebox.showerror("Error de MongoDB", f"Fallo al generar la factura: {e}")

    def remove_invoice(self):
        """Elimina la factura seleccionada."""
        selected_item = self.tree.focus()
        if selected_item:
            invoice_id = self.tree.item(selected_item, 'values')[0]
            
            if messagebox.askyesno("Confirmar Eliminación", f"¿Seguro que quieres eliminar la Factura {invoice_id}?"):
                try:
                    self.db_manager.delete_invoice(invoice_id)
                    messagebox.showinfo("Éxito", "Factura eliminada.")
                    self.load_invoices()
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo eliminar la factura: {e}")

    def view_invoice_details(self):
        """Muestra los detalles completos de la factura seleccionada."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Aviso", "Por favor, selecciona una factura para ver sus detalles.")
            return
            
        invoice_id = self.tree.item(selected_item, 'values')[0]
        try:
            invoice = self.db_manager.get_invoice_details(invoice_id)
            if invoice:
                InvoiceDetailsWindow(self, invoice)
            else:
                messagebox.showerror("Error", "No se encontró la factura seleccionada.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar los detalles: {e}")

    def edit_invoice(self):
        """Abre la ventana de edición de la factura seleccionada."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Aviso", "Por favor, selecciona una factura para editar.")
            return
            
        invoice_id = self.tree.item(selected_item, 'values')[0]
        try:
            invoice = self.db_manager.get_invoice_details(invoice_id)
            if invoice:
                EditInvoiceWindow(self, self.db_manager, invoice, self.load_invoices)
            else:
                messagebox.showerror("Error", "No se encontró la factura seleccionada.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar la factura: {e}")


class InvoiceDetailsWindow(tk.Toplevel):
    def __init__(self, parent, invoice_data):
        super().__init__(parent)
        self.title(f"Detalles de Factura - {invoice_data['numero_factura']}")
        self.geometry("800x600")
        
        # Modal
        self.transient(parent)
        self.grab_set()

        
        
        self.create_widgets(invoice_data)

    def create_widgets(self, invoice):
        # Frame principal con scroll
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Canvas con scrollbar
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")

        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)

        # Frame para el contenido
        content_frame = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=content_frame, anchor="nw")

        # Frame para información del emisor
        emisor_frame = ttk.LabelFrame(content_frame, text="Datos del Emisor")
        emisor_frame.pack(fill="x", padx=5, pady=5)

        datos_emisor = invoice.get('datos_fiscales_emisor', {})
        emisor_labels = [
            ("Razón Social:", datos_emisor.get('razon_social', '')),
            ("RFC:", datos_emisor.get('rfc', ''))
        ]

        for i, (label, value) in enumerate(emisor_labels):
            ttk.Label(emisor_frame, text=label, font=('', 10, 'bold')).grid(row=i, column=0, padx=5, pady=2, sticky="w")
            ttk.Label(emisor_frame, text=value).grid(row=i, column=1, padx=5, pady=2, sticky="w")

        # Frame para información del receptor
        receptor_frame = ttk.LabelFrame(content_frame, text="Datos del Cliente")
        receptor_frame.pack(fill="x", padx=5, pady=5)

        datos_receptor = invoice.get('datos_fiscales_cliente', {})
        receptor_labels = [
            ("Nombre/Razón Social:", datos_receptor.get('nombre_receptor', '')),
            ("RFC:", datos_receptor.get('rfc_receptor', '')),
            ("Uso CFDI:", datos_receptor.get('uso_cfdi', ''))
        ]

        for i, (label, value) in enumerate(receptor_labels):
            ttk.Label(receptor_frame, text=label, font=('', 10, 'bold')).grid(row=i, column=0, padx=5, pady=2, sticky="w")
            ttk.Label(receptor_frame, text=value).grid(row=i, column=1, padx=5, pady=2, sticky="w")

        # Información de la factura
        fact_frame = ttk.LabelFrame(content_frame, text="Información General")
        fact_frame.pack(fill="x", padx=5, pady=5)
        
        fact_labels = [
            ("Número de Factura:", invoice['numero_factura']),
            ("Fecha de Emisión:", invoice['fecha_emision'].strftime('%Y-%m-%d %H:%M')),
            ("ID de Pedido:", str(invoice['pedido_id'])),
            ("Subtotal:", f"${invoice.get('monto_base', 0):.2f}"),
            ("IVA (16%):", f"${invoice.get('impuestos_detalles', [{}])[0].get('monto', 0):.2f}"),
            ("Total Facturado:", f"${invoice['total_facturado']:.2f}")
        ]

        for i, (label, value) in enumerate(fact_labels):
            ttk.Label(fact_frame, text=label, font=('', 10, 'bold')).grid(row=i, column=0, padx=5, pady=2, sticky="w")
            ttk.Label(fact_frame, text=value).grid(row=i, column=1, padx=5, pady=2, sticky="w")

        # Detalles de los items
        items_frame = ttk.LabelFrame(content_frame, text="Items Facturados")
        items_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Treeview para los items (mostrar SKU y variante como en pedidos)
        self.items_tree = ttk.Treeview(items_frame, columns=('SKU', 'Producto', 'Cantidad', 'Precio', 'Subtotal'), show='headings')
        self.items_tree.heading('SKU', text='SKU')
        self.items_tree.heading('Producto', text='Producto')
        self.items_tree.heading('Cantidad', text='Cantidad')
        self.items_tree.heading('Precio', text='Precio Unitario')
        self.items_tree.heading('Subtotal', text='Subtotal')
        
        self.items_tree.column('SKU', width=120)
        self.items_tree.column('Producto', width=260)
        self.items_tree.column('Cantidad', width=100)
        self.items_tree.column('Precio', width=120)
        self.items_tree.column('Subtotal', width=120)

        # Scrollbar para los items
        scrollbar = ttk.Scrollbar(items_frame, orient="vertical", command=self.items_tree.yview)
        self.items_tree.configure(yscrollcommand=scrollbar.set)
        
        # Empaquetar tree y scrollbar
        self.items_tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y")

        # Llenar items (con SKU y descripción incluyendo variantes)
        for item in invoice.get('items_facturados', []):
            subtotal = item['cantidad'] * item['precio_unitario_compra']
            display_name = item.get('nombre_producto', '')
            variant_chars = item.get('variant_characteristics') or item.get('characteristics') or {}
            if isinstance(variant_chars, dict) and variant_chars:
                parts = []
                for k, v in variant_chars.items():
                    parts.append(f"{k}: {v}")
                display_name = f"{display_name} ({', '.join(parts)})"
            self.items_tree.insert('', tk.END, values=(
                item.get('sku', ''),
                display_name,
                item['cantidad'],
                f"${item['precio_unitario_compra']:.2f}",
                f"${subtotal:.2f}"
            ))

        # Botón de cerrar
        ttk.Button(content_frame, text="Cerrar", command=self.destroy).pack(pady=10)

        # Actualizar geometría del canvas
        content_frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))


class EditInvoiceWindow(tk.Toplevel):
    def __init__(self, parent, db_manager, invoice_data, callback):
        super().__init__(parent)
        self.db_manager = db_manager
        self.invoice_data = invoice_data
        self.callback = callback
        
        self.title(f"Editar Factura - {invoice_data['numero_factura']}")
        self.geometry("800x600")
        
        # Modal
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()

    def create_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Información general
        general_frame = ttk.LabelFrame(main_frame, text="Información General")
        general_frame.pack(fill="x", padx=5, pady=5)

        # Campos editables
        self.entries = {}
        
        # Número de factura (no editable)
        ttk.Label(general_frame, text="Número de Factura:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        ttk.Label(general_frame, text=self.invoice_data['numero_factura']).grid(row=0, column=1, padx=5, pady=2, sticky="w")

        # Fecha de emisión
        ttk.Label(general_frame, text="Fecha de Emisión:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        fecha_str = self.invoice_data['fecha_emision'].strftime('%Y-%m-%d %H:%M')
        ttk.Label(general_frame, text=fecha_str).grid(row=1, column=1, padx=5, pady=2, sticky="w")

        # Items de la factura
        items_frame = ttk.LabelFrame(main_frame, text="Items Facturados")
        items_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Treeview para items
        self.items_tree = ttk.Treeview(items_frame, 
                                     columns=('Producto', 'Cantidad', 'Precio', 'Subtotal'),
                                     show='headings')
        self.items_tree.heading('Producto', text='Producto')
        self.items_tree.heading('Cantidad', text='Cantidad')
        self.items_tree.heading('Precio', text='Precio Unitario')
        self.items_tree.heading('Subtotal', text='Subtotal')
        
        self.items_tree.column('Producto', width=200)
        self.items_tree.column('Cantidad', width=100)
        self.items_tree.column('Precio', width=100)
        self.items_tree.column('Subtotal', width=100)
        
        self.items_tree.pack(fill="both", expand=True, padx=5, pady=5)

        # Cargar items
        self.load_items()

        # Frame para edición de items
        edit_item_frame = ttk.LabelFrame(main_frame, text="Editar Item")
        edit_item_frame.pack(fill="x", padx=5, pady=5)

        # Campos para editar item
        ttk.Label(edit_item_frame, text="Cantidad:").grid(row=0, column=0, padx=5, pady=2)
        self.cantidad_var = tk.StringVar()
        self.cantidad_entry = ttk.Entry(edit_item_frame, textvariable=self.cantidad_var)
        self.cantidad_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(edit_item_frame, text="Precio Unitario:").grid(row=0, column=2, padx=5, pady=2)
        self.precio_var = tk.StringVar()
        self.precio_entry = ttk.Entry(edit_item_frame, textvariable=self.precio_var)
        self.precio_entry.grid(row=0, column=3, padx=5, pady=2)

        # Botón para actualizar item
        ttk.Button(edit_item_frame, text="Actualizar Item", 
                  command=self.update_item).grid(row=0, column=4, padx=5, pady=2)

        # Bind para selección de items
        self.items_tree.bind('<<TreeviewSelect>>', self.on_item_select)

        # Botones de acción
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", padx=5, pady=10)
        
        ttk.Button(button_frame, text="Guardar Cambios", 
                  command=self.save_changes).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", 
                  command=self.destroy).pack(side=tk.LEFT, padx=5)

    def load_items(self):
        """Carga los items en el Treeview"""
        for item in self.items_tree.get_children():
            self.items_tree.delete(item)

        for i, item in enumerate(self.invoice_data.get('items_facturados', [])):
            subtotal = item['cantidad'] * item['precio_unitario_compra']
            self.items_tree.insert('', tk.END,
                                values=(item['nombre_producto'],
                                       item['cantidad'],
                                       f"${item['precio_unitario_compra']:.2f}",
                                       f"${subtotal:.2f}"),
                                tags=(str(i),))

    def on_item_select(self, event):
        """Maneja la selección de un item en el Treeview"""
        selected_item = self.items_tree.selection()
        if selected_item:
            item_index = int(self.items_tree.item(selected_item[0], 'tags')[0])
            item = self.invoice_data['items_facturados'][item_index]
            
            self.cantidad_var.set(str(item['cantidad']))
            self.precio_var.set(str(item['precio_unitario_compra']))

    def update_item(self):
        """Actualiza un item seleccionado"""
        selected_item = self.items_tree.selection()
        if not selected_item:
            messagebox.showwarning("Aviso", "Por favor, selecciona un item para actualizar.")
            return

        try:
            cantidad = float(self.cantidad_var.get())
            precio = float(self.precio_var.get())
            
            if cantidad <= 0 or precio <= 0:
                raise ValueError("La cantidad y el precio deben ser mayores a 0")
                
            item_index = int(self.items_tree.item(selected_item[0], 'tags')[0])
            
            # Actualizar item en los datos
            self.invoice_data['items_facturados'][item_index]['cantidad'] = cantidad
            self.invoice_data['items_facturados'][item_index]['precio_unitario_compra'] = precio
            
            # Recalcular total
            self.invoice_data['total_facturado'] = sum(
                item['cantidad'] * item['precio_unitario_compra'] 
                for item in self.invoice_data['items_facturados']
            )
            
            # Recargar items
            self.load_items()
            
        except ValueError as e:
            messagebox.showerror("Error", "Por favor, ingresa valores numéricos válidos.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar el item: {str(e)}")

    def save_changes(self):
        """Guarda todos los cambios en la factura"""
        try:
            # Actualizar la factura en la base de datos
            self.db_manager.update_invoice(str(self.invoice_data['_id']), self.invoice_data)
            messagebox.showinfo("Éxito", "Factura actualizada correctamente.")
            self.callback()  # Recargar la lista de facturas
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar los cambios: {str(e)}")