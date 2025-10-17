import tkinter as tk
from tkinter import ttk, messagebox
from bson.objectid import ObjectId

# La clase MongoManager se importa en app.py

class OrderCrudFrame(ttk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.db_manager = db_manager
        self.products_data = {} # Diccionario para mapear SKU -> Datos del producto
        self.current_order_items = [] # Array temporal para ítems del pedido actual
        self.invoices_frame = None    # Referencia al frame de facturas
        self.create_widgets()
        self.load_data()

    def set_invoices_frame(self, invoices_frame):
        """Permite referenciar el frame de facturas para notificar recarga."""
        self.invoices_frame = invoices_frame

    def create_widgets(self):
        # --- FRAME PRINCIPAL (Input y Botones) ---
        main_frame = ttk.LabelFrame(self, text="Crear Nuevo Pedido")
        main_frame.pack(padx=10, pady=10, fill="x")
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(3, weight=1)
        
        # Primera columna - Información del Cliente
        ttk.Label(main_frame, text="Información del Cliente", font=('Helvetica', 10, 'bold')).grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="w")
        
        ttk.Label(main_frame, text="Cliente:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.client_combo = ttk.Combobox(main_frame, state="readonly")
        self.client_combo.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        self.client_combo.bind('<<ComboboxSelected>>', self.on_client_selected)
        
        # Segunda columna - Información de Costos
        ttk.Label(main_frame, text="Información de Costos", font=('Helvetica', 10, 'bold')).grid(row=0, column=2, columnspan=2, padx=5, pady=5, sticky="w")
        
        ttk.Label(main_frame, text="Subtotal:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.subtotal_label = ttk.Label(main_frame, text="0.00")
        self.subtotal_label.grid(row=1, column=3, padx=5, pady=5, sticky="w")

        ttk.Label(main_frame, text="Impuestos (16%):").grid(row=2, column=2, padx=5, pady=5, sticky="w")
        self.tax_label = ttk.Label(main_frame, text="0.00")
        self.tax_label.grid(row=2, column=3, padx=5, pady=5, sticky="w")

        ttk.Label(main_frame, text="Costo Envío:").grid(row=3, column=2, padx=5, pady=5, sticky="w")
        self.shipping_cost_entry = ttk.Entry(main_frame)
        self.shipping_cost_entry.insert(0, "50.00")
        self.shipping_cost_entry.grid(row=3, column=3, padx=5, pady=5, sticky="ew")

        ttk.Label(main_frame, text="Total Final:").grid(row=4, column=2, padx=5, pady=5, sticky="w")
        self.total_label = ttk.Label(main_frame, text="0.00", font=('Helvetica', 10, 'bold'))
        self.total_label.grid(row=4, column=3, padx=5, pady=5, sticky="w")
        
        # Información de Estado
        ttk.Label(main_frame, text="Estado:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.status_combo = ttk.Combobox(main_frame, values=["Pendiente de pago", "Pagado", "En proceso", "Enviado", "Entregado"], state="readonly")
        self.status_combo.set("Pendiente de pago")
        self.status_combo.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        # Dirección de Envío
        ttk.Label(main_frame, text="Dirección de Envío:", font=('Helvetica', 10, 'bold')).grid(row=3, column=0, columnspan=2, padx=5, pady=5, sticky="w")
        self.shipping_address_text = tk.Text(main_frame, height=3, width=30)
        self.shipping_address_text.grid(row=4, column=0, columnspan=2, padx=5, pady=5, sticky="ew")

        # Frame de Botones
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=4, pady=10)
        
        ttk.Button(button_frame, text="Cargar Dirección del Cliente", command=self.load_client_address).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Crear Pedido", command=self.add_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Eliminar Pedido", command=self.remove_order).pack(side=tk.LEFT, padx=5)


        # --- FRAME DE GESTIÓN DE ÍTEMS ---
        items_frame = ttk.LabelFrame(self, text="Items del Pedido")
        items_frame.pack(padx=10, pady=10, fill="both", expand=True)
        
        # Configurar el grid
        items_frame.columnconfigure(0, weight=3)  # La columna del combobox será más ancha
        items_frame.columnconfigure(1, weight=0)  # Columna de la etiqueta Cant
        items_frame.columnconfigure(2, weight=0)  # Columna de la entrada de cantidad
        items_frame.columnconfigure(3, weight=0)  # Columna del botón
        items_frame.rowconfigure(1, weight=1)     # La fila del Treeview se expandirá
        
        # Selección de Producto (Combobox)
        self.product_combobox = ttk.Combobox(items_frame, state="readonly", width=50)
        self.product_combobox.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        # Evento para debugging
        self.product_combobox.bind('<<ComboboxSelected>>', self.on_product_selected)
        
        # Cantidad
        ttk.Label(items_frame, text="Cant:").grid(row=0, column=1, padx=5, pady=5, sticky="w")
        self.quantity_entry = ttk.Entry(items_frame, width=5)
        self.quantity_entry.insert(0, "1")
        self.quantity_entry.grid(row=0, column=2, padx=5, pady=5, sticky="w")

        # Botón Añadir Item
        ttk.Button(items_frame, text="Añadir Item", command=self.add_item_to_order).grid(row=0, column=3, padx=5, pady=5)
        
        # Frame para el Treeview y Scrollbar
        tree_frame = ttk.Frame(items_frame)
        tree_frame.grid(row=1, column=0, columnspan=4, padx=5, pady=5, sticky="nsew")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview de Ítems Temporales
        self.temp_items_tree = ttk.Treeview(tree_frame, 
                                          columns=('SKU', 'Nombre', 'Precio', 'Cantidad', 'Subtotal'),
                                          show='headings',
                                          height=5,
                                          yscrollcommand=scrollbar.set)
                                          
        # Configurar columnas del Treeview
        self.temp_items_tree.heading('SKU', text='SKU')
        self.temp_items_tree.heading('Nombre', text='Producto')
        self.temp_items_tree.heading('Precio', text='Precio U.')
        self.temp_items_tree.heading('Cantidad', text='Cant.')
        self.temp_items_tree.heading('Subtotal', text='Subtotal')
        
        # Ajustar anchos de columnas
        self.temp_items_tree.column('SKU', width=100, stretch=tk.NO)
        self.temp_items_tree.column('Nombre', width=200, stretch=True)
        self.temp_items_tree.column('Precio', width=80, stretch=tk.NO)
        self.temp_items_tree.column('Cantidad', width=60, stretch=tk.NO)
        self.temp_items_tree.column('Subtotal', width=80, stretch=tk.NO)
        
        # Empaquetar Treeview y configurar scrollbar
        self.temp_items_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.temp_items_tree.yview)
        
        # Botón para eliminar item seleccionado
        ttk.Button(items_frame, text="Eliminar Item", 
                  command=self.remove_selected_item).grid(row=2, column=0, pady=5)
        
        # Etiqueta de Total Provisional
        #self.total_provisional_label = ttk.Label(items_frame, text="Total Provisional: $0.00")
        #self.total_provisional_label.grid(row=2, column=0, columnspan=4, pady=5)


        # --- TREEVIEW PRINCIPAL (Lista de Pedidos) ---
        tree_frame = ttk.LabelFrame(self, text="Historial de Pedidos")
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Crear Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview Mejorado
        self.tree = ttk.Treeview(tree_frame, columns=(
            'ID', 'Cliente', 'Fecha', 'Estado', 'Subtotal', 'Impuestos', 
            'Envío', 'Total', 'Items'), show='headings', yscrollcommand=scrollbar.set)
        
        # Configurar columnas
        columns_config = {
            'ID': {'text': 'ID Pedido', 'width': 100},
            'Cliente': {'text': 'Cliente ID', 'width': 100},
            'Fecha': {'text': 'Fecha Pedido', 'width': 150},
            'Estado': {'text': 'Estado', 'width': 120},
            'Subtotal': {'text': 'Subtotal', 'width': 80},
            'Impuestos': {'text': 'Impuestos', 'width': 80},
            'Envío': {'text': 'Envío', 'width': 80},
            'Total': {'text': 'Total', 'width': 80},
            'Items': {'text': '# Items', 'width': 60}
        }
        
        for col, config in columns_config.items():
            self.tree.heading(col, text=config['text'])
            self.tree.column(col, width=config['width'], stretch=tk.NO)
        
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)
        scrollbar.config(command=self.tree.yview)
        
        # Binding para mostrar detalles
        self.tree.bind('<<TreeviewSelect>>', self.on_order_select)

    # --- Métodos de Lógica ---
    
    def on_client_selected(self, event):
        """Maneja la selección de un cliente en el combobox"""
        selected = self.client_combo.get()
        if selected in self.client_data:
            client_id = self.client_data[selected]
            # Cargar automáticamente la dirección del cliente
            self.load_client_address()
    
    def on_product_selected(self, event):
        """Manejador del evento de selección del combobox de productos"""
        selected = self.product_combobox.get()
        

    def load_data(self):
        """Carga los productos disponibles, clientes y los pedidos existentes."""
        
        # 1. Cargar clientes para el Combobox
        clients = self.db_manager.get_all_customers()
        client_list = []
        if clients:
            for client in clients:
                # Formatear la entrada del combo: "ID - Nombre (RFC)"
                display_text = f"{client['_id']} - {client.get('nombre_completo', 'N/A')} "
                client_list.append((str(client['_id']), display_text))
            
            # Configurar el Combobox de clientes
            self.client_combo['values'] = [item[1] for item in client_list]  # Solo los textos de display
            self.client_data = {item[1]: item[0] for item in client_list}    # Mapeo texto -> ID
            
            if client_list:
                self.client_combo.current(0)  # Seleccionar el primer cliente
        
        # 2. Cargar productos disponibles para el Combobox (incluyendo variantes)
        products = self.db_manager.get_available_products_for_order()
        
        # Limpiar datos anteriores
        self.products_data = {}
        product_names = []
        
        if not products:
            print("No hay productos disponibles con stock")
        else:
            # Preparar datos para el combobox
            for p in products:
                # Solo agregar productos que tengan variantes
                variants = self.db_manager.get_product_variants(str(p['_id']))
                if variants:
                    # Agregar el producto base solo si tiene variantes
                    key = f"{p['nombre']} (Producto Base)"
                    product_names.append(key)
                    self.products_data[key] = {
                        'id': str(p['_id']),
                        'sku': p.get('sku', 'N/A'),
                        'nombre': p['nombre'],
                        'precio': 0,  # Los productos base no tienen precio
                        'type': 'product'
                    }
                
                # Agregar las variantes del producto
                variants = self.db_manager.get_product_variants(str(p['_id']))
                for variant in variants:
                    # Crear una descripción de las características
                    char_desc = []
                    for k, v in variant.items():
                        if k not in ['_id', 'producto_id', 'precio', 'stock', 'sku']:
                            char_desc.append(f"{k}: {v}")
                    
                    variant_key = f"{variant.get('sku', '')} - {p['nombre']} ({', '.join(char_desc)})"
                    product_names.append(variant_key)
                    self.products_data[variant_key] = {
                        'id': str(variant['_id']),
                        'sku': variant.get('sku', ''),
                        'nombre': p['nombre'],
                        'precio': variant['precio'],
                        'type': 'variant',
                        'product_id': str(p['_id']),
                        'characteristics': {k: v for k, v in variant.items() 
                                          if k not in ['_id', 'producto_id', 'precio', 'stock', 'sku']}
                    }
            
            # Configurar el Combobox
            self.product_combobox['values'] = tuple(product_names)
            
            if product_names:
                self.product_combobox.current(0)  # Establecer el primer índice
            
            # Habilitar o deshabilitar controles
            state = 'normal' if product_names else 'disabled'
            self.quantity_entry.configure(state=state)
            self.product_combobox.configure(state='readonly' if product_names else 'disabled')
            
        # 2. Cargar historial de pedidos
        self.load_orders()
            
        # 2. Cargar historial de pedidos
        self.load_orders()

    def load_orders(self):
        """Carga los pedidos en el Treeview principal."""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        orders = self.db_manager.get_all_orders()
        
        for o in orders:
            item_count = sum(item['cantidad'] for item in o.get('items', []))
            date_str = o.get('fecha_pedido').strftime('%Y-%m-%d %H:%M') if o.get('fecha_pedido') else ''
            
            self.tree.insert('', tk.END, 
                           values=(
                               str(o['_id']),
                               str(o['cliente_id']),
                               date_str,
                               o.get('estado', 'Pendiente'),
                               f"{o.get('subtotal', 0):.2f}",
                               f"{o.get('impuestos', 0):.2f}",
                               f"{o.get('costo_envio', 0):.2f}",
                               f"{o.get('total_pagado', 0):.2f}",
                               item_count
                           ))

    def update_temp_items_tree(self):
        """Actualiza el Treeview de ítems temporales y todos los totales."""
        for item in self.temp_items_tree.get_children():
            self.temp_items_tree.delete(item)
            
        subtotal = 0
        for i, item in enumerate(self.current_order_items):
            item_subtotal = item['precio_unitario_compra'] * item['cantidad']
            subtotal += item_subtotal
            
            # Crear nombre descriptivo que incluya características si es variante
            display_name = item['nombre_producto']
            if item.get('type') == 'variant' and item.get('variant_characteristics'):
                char_desc = []
                for k, v in item['variant_characteristics'].items():
                    char_desc.append(f"{k}: {v}")
                if char_desc:
                    display_name += f" ({', '.join(char_desc)})"
            
            self.temp_items_tree.insert('', tk.END, 
                                      values=(item['sku'], 
                                             display_name, 
                                             f"{item['precio_unitario_compra']:.2f}", 
                                             item['cantidad'], 
                                             f"{item_subtotal:.2f}"),
                                      tags=(str(i),))  # Agregar índice como tag
        
        # Calcular todos los totales
        self.update_totals(subtotal)
        
    def remove_selected_item(self):
        """Elimina el item seleccionado de la lista temporal"""
        selected_item = self.temp_items_tree.selection()
        if not selected_item:
            messagebox.showwarning("Advertencia", "Por favor, seleccione un item para eliminar")
            return
            
        try:
            # Obtener el índice del item desde sus tags
            item_index = int(self.temp_items_tree.item(selected_item[0])['tags'][0])
            # Eliminar el item de la lista
            self.current_order_items.pop(item_index)
            # Actualizar el treeview
            self.update_temp_items_tree()
        except Exception as e:
            #messagebox.showerror("Error", f"Error al eliminar el item: {str(e)}")
            print("error")


    def add_item_to_order(self):
        """Añade un producto o variante al array temporal del pedido."""
        try:
            selected_key = self.product_combobox.get()
            quantity = int(self.quantity_entry.get())
            if quantity <= 0:
                raise ValueError("Cantidad debe ser mayor a cero.")
                
            product_info = self.products_data[selected_key]
            
            # Verificar si el producto/variante ya está en la lista
            for item in self.current_order_items:
                if item['producto_id'] == product_info['id']:
                    item['cantidad'] += quantity
                    self.update_temp_items_tree()
                    self.quantity_entry.delete(0, tk.END)
                    self.quantity_entry.insert(0, "1")
                    return
            
            # Si no existe, crear nuevo item
            new_item = {
                "producto_id": product_info['id'], 
                "sku": product_info['sku'],
                "nombre_producto": product_info['nombre'],
                "cantidad": quantity,
                "precio_unitario_compra": product_info['precio'],
                "type": product_info.get('type', 'product')  # Agregar tipo
            }
            
            # Si es una variante, agregar información adicional
            if product_info.get('type') == 'variant':
                new_item['variant_characteristics'] = product_info.get('characteristics', {})
                new_item['product_id'] = product_info.get('product_id')
            
            self.current_order_items.append(new_item)
            self.update_temp_items_tree()
            
            # Resetear cantidad y mantener el producto seleccionado
            self.quantity_entry.delete(0, tk.END)
            self.quantity_entry.insert(0, "1")
            
        except ValueError as e:
            messagebox.showerror("Error de Datos", f"Datos inválidos: {e}")
        except KeyError:
            messagebox.showerror("Error", "Selecciona un producto válido.")


    def add_order(self):
        """Crea el documento de pedido final en MongoDB."""
        try:
            # Validaciones iniciales
            selected_client = self.client_combo.get()
            if not selected_client or selected_client not in self.client_data:
                messagebox.showerror("Error", "Por favor, seleccione un cliente válido.")
                return
                
            client_id = self.client_data[selected_client]
            if not ObjectId.is_valid(client_id):
                messagebox.showerror("Error", "ID de cliente inválido.")
                return
            
            if not self.current_order_items:
                messagebox.showerror("Error", "El pedido debe tener al menos un ítem.")
                return
            
            # Calcular totales finales
            subtotal = sum(item['precio_unitario_compra'] * item['cantidad'] 
                         for item in self.current_order_items)
            totals = self.update_totals(subtotal)
            
            # Preparar el documento final
            order_data = {
                'cliente_id': client_id,
                'estado': self.status_combo.get(),
                'items': self.current_order_items,
                'subtotal': totals['subtotal'],
                'impuestos': totals['impuestos'],
                'costo_envio': totals['costo_envio'],
                'total_pagado': totals['total_pagado']
            }
            
            # Agregar dirección de envío si existe
            shipping_address = self.shipping_address_text.get('1.0', tk.END).strip()
            if shipping_address:
                # Parsear la dirección del Text widget
                address_lines = shipping_address.split('\n')
                if len(address_lines) >= 3:
                    ciudad_cp = address_lines[1].split(',')
                    order_data['direccion_envio'] = {
                        'calle': address_lines[0],
                        'ciudad': ciudad_cp[0].strip(),
                        'codigo_postal': ciudad_cp[1].strip() if len(ciudad_cp) > 1 else '',
                        'pais': address_lines[2].strip()
                    }
            
            # Insertar en la base de datos
            self.db_manager.create_order(order_data)
            messagebox.showinfo("Éxito", "Pedido creado y stock actualizado.")
            # --- Notificar a InvoiceCrudFrame que refresque los pedidos facturables y/o la lista de facturas ---
            if self.invoices_frame is not None:
                self.invoices_frame.load_orders_combo()
                self.invoices_frame.load_invoices()
            # Limpiar y recargar
            self.current_order_items = []
            self.update_temp_items_tree()
            self.load_orders()
            self.shipping_address_text.delete('1.0', tk.END)
            
        except Exception as e:
            messagebox.showerror("Error de Creación", f"Fallo al crear el pedido: {e}")

    def update_totals(self, subtotal):
        """Actualiza todos los totales en la interfaz"""
        try:
            # Impuestos (16%)
            tax = round(subtotal * 0.16, 2)  # Redondear a 2 decimales
            shipping = float(self.shipping_cost_entry.get() or 0)  # Si está vacío, usar 0
            total = round(subtotal + tax + shipping, 2)  # Redondear el total final
            
            # Actualizar etiquetas en el panel de información de costos
            self.subtotal_label.config(text=f"${subtotal:.2f}")
            self.tax_label.config(text=f"${tax:.2f}")
            self.total_label.config(text=f"${total:.2f}")
            
            # Actualizar etiqueta de total provisional en el frame de items
            #provisional = f"Total Provisional: ${total:.2f} (Subtotal: ${subtotal:.2f} + IVA: ${tax:.2f} + Envío: ${shipping:.2f})"
            #self.total_provisional_label.config(text=provisional)
            
            return {
                'subtotal': subtotal,
                'impuestos': tax,
                'costo_envio': shipping,
                'total_pagado': total
            }
        except ValueError:
            messagebox.showwarning("Advertencia", "Ingrese un costo de envío válido")
            # Restablecer el costo de envío a 0
            self.shipping_cost_entry.delete(0, tk.END)
            self.shipping_cost_entry.insert(0, "0.00")
            return self.update_totals(subtotal)  # Recalcular con el valor corregido

    def load_client_address(self):
        """Carga la dirección del cliente seleccionado"""
        selected_client = self.client_combo.get()
        if not selected_client or selected_client not in self.client_data:
            messagebox.showwarning("Advertencia", "Por favor, seleccione un cliente")
            return
            
        client_id = self.client_data[selected_client]
            
        try:
            # Obtener cliente y sus datos fiscales
            client = self.db_manager.get_customer(client_id)
            if client and client.get('datos_fiscales'):
                self.show_address_selector(client['datos_fiscales'])
            else:
                messagebox.showwarning("Advertencia", "Cliente no encontrado o sin direcciones registradas")
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar la dirección: {str(e)}")
            
    def show_address_selector(self, direcciones):
        """Muestra una ventana para seleccionar entre las diferentes direcciones fiscales"""
        # Crear ventana de selección
        selector = tk.Toplevel(self)
        selector.title("Seleccionar Dirección de Envío")
        selector.geometry("600x400")
        selector.transient(self)
        selector.grab_set()
        
        # Frame principal
        main_frame = ttk.Frame(selector)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Label de instrucción
        ttk.Label(main_frame, text="Seleccione la dirección de envío:", 
                 font=('Helvetica', 10, 'bold')).pack(pady=5)
        
        # Frame para el Treeview
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview para mostrar las direcciones
        columns = ('Calle', 'Ciudad', 'CP', 'País')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', 
                           height=10, yscrollcommand=scrollbar.set)
        
        # Configurar columnas
        tree.heading('Calle', text='Calle')
        tree.heading('Ciudad', text='Ciudad')
        tree.heading('CP', text='Código Postal')
        tree.heading('País', text='País')
        
        tree.column('Calle', width=200)
        tree.column('Ciudad', width=150)
        tree.column('CP', width=100)
        tree.column('País', width=100)
        
        # Empaquetar Treeview
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=tree.yview)
        
        # Insertar datos
        for i, dir in enumerate(direcciones):
            tree.insert('', tk.END, 
                       values=(dir.get('calle', ''),
                              dir.get('ciudad', ''),
                              dir.get('codigo_postal', ''),
                              dir.get('pais', '')),
                       tags=(str(i),))
        
        def on_select():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Advertencia", "Por favor, seleccione una dirección")
                return
                
            # Obtener el índice de la dirección seleccionada
            index = int(tree.item(selected[0])['tags'][0])
            dir = direcciones[index]
            
            # Formatear la dirección para el Text widget
            address_text = f"{dir.get('calle', '')}\n"
            address_text += f"{dir.get('ciudad', '')}, {dir.get('codigo_postal', '')}\n"
            address_text += f"{dir.get('pais', '')}"
            
            # Actualizar el Text widget
            self.shipping_address_text.delete('1.0', tk.END)
            self.shipping_address_text.insert('1.0', address_text)
            
            # Cerrar la ventana
            selector.destroy()
        
        # Frame para botones
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=10)
        
        # Botones
        ttk.Button(button_frame, text="Seleccionar", command=on_select).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=selector.destroy).pack(side=tk.LEFT, padx=5)

    def on_order_select(self, event):
        """Maneja la selección de un pedido en el Treeview"""
        selected_item = self.tree.focus()
        if selected_item:
            # Obtener el pedido completo de la base de datos
            order_id = self.tree.item(selected_item, 'values')[0]
            try:
                order = self.db_manager.get_order(order_id)
                if order:
                    # Mostrar detalles en una ventana emergente
                    self.show_order_details(order)
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar los detalles del pedido: {str(e)}")

    def show_order_details(self, order):
        """Muestra una ventana con los detalles completos del pedido"""
        details_window = tk.Toplevel(self)
        details_window.title(f"Detalles del Pedido {order['_id']}")
        details_window.geometry("600x400")
        
        # Frame principal
        main_frame = ttk.Frame(details_window)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Información general
        ttk.Label(main_frame, text="Información del Pedido", font=('Helvetica', 12, 'bold')).pack(pady=5)
        
        info_text = f"ID: {order['_id']}\n"
        info_text += f"Cliente: {order['cliente_id']}\n"
        info_text += f"Fecha: {order['fecha_pedido'].strftime('%Y-%m-%d %H:%M')}\n"
        info_text += f"Estado: {order['estado']}\n\n"
        
        info_text += "Dirección de Envío:\n"
        if 'direccion_envio' in order:
            addr = order['direccion_envio']
            info_text += f"{addr.get('calle', '')}\n"
            info_text += f"{addr.get('ciudad', '')}, {addr.get('codigo_postal', '')}\n"
            info_text += f"{addr.get('pais', '')}\n\n"
        
        info_text += f"Subtotal: ${order.get('subtotal', 0):.2f}\n"
        info_text += f"Impuestos: ${order.get('impuestos', 0):.2f}\n"
        info_text += f"Envío: ${order.get('costo_envio', 0):.2f}\n"
        info_text += f"Total: ${order.get('total_pagado', 0):.2f}\n"
        
        ttk.Label(main_frame, text=info_text, justify=tk.LEFT).pack(pady=5)
        
        # Lista de items
        ttk.Label(main_frame, text="Items del Pedido", font=('Helvetica', 10, 'bold')).pack(pady=5)
        
        # Treeview para items
        tree = ttk.Treeview(main_frame, columns=('SKU', 'Producto', 'Precio', 'Cantidad', 'Subtotal'), show='headings', height=5)
        tree.heading('SKU', text='SKU')
        tree.heading('Producto', text='Producto')
        tree.heading('Precio', text='Precio U.')
        tree.heading('Cantidad', text='Cant.')
        tree.heading('Subtotal', text='Subtotal')
        
        for item in order.get('items', []):
            subtotal = item['precio_unitario_compra'] * item['cantidad']
            tree.insert('', tk.END, values=(
                item['sku'],
                item['nombre_producto'],
                f"{item['precio_unitario_compra']:.2f}",
                item['cantidad'],
                f"{subtotal:.2f}"
            ))
            
        tree.pack(fill="both", expand=True, pady=5)
        
        # Botón de cerrar
        ttk.Button(main_frame, text="Cerrar", command=details_window.destroy).pack(pady=10)

    def remove_order(self):
        """Elimina el pedido seleccionado y restaura el stock."""
        selected_item = self.tree.focus()
        if selected_item:
            order_id = self.tree.item(selected_item, 'values')[0]
            
            if messagebox.askyesno("Confirmar", f"¿Eliminar Pedido {order_id}? ¡Se restaurará el stock!"):
                try:
                    self.db_manager.delete_order(order_id)
                    messagebox.showinfo("Éxito", "Pedido eliminado y stock restaurado.")
                    self.load_orders()
                    # --- Notificar a InvoiceCrudFrame que refresque los pedidos facturables y/o la lista de facturas ---
                    if self.invoices_frame is not None:
                        self.invoices_frame.load_orders_combo()
                        self.invoices_frame.load_invoices()
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo eliminar el pedido: {e}")