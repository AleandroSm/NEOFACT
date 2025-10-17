import tkinter as tk
from tkinter import ttk, messagebox
from bson.objectid import ObjectId



class ProductCrudFrame(ttk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.db_manager = db_manager
        self.selected_id = None
        self.editing_mode = False
        self.categories_dict = {}  # Para mantener el mapeo de nombres a IDs
        self.current_characteristics = []  # Lista para mantener las características del producto
        self.orders_frame = None  # Referencia al frame de pedidos (OrderCrudFrame)
        self.create_widgets()
        self.load_products()

    def set_orders_frame(self, orders_frame):
        """Permite la referencia al frame de pedidos para poder notificar recargas."""
        self.orders_frame = orders_frame

    def refresh_categories(self):
        """Método público para actualizar la lista de categorías"""
        current_selection = self.category_combobox.get()
        self.load_categories()
        # Intentar mantener la selección actual si aún existe
        if current_selection in self.categories_dict:
            self.category_combobox.set(current_selection)

    def load_categories(self):
        # Obtener todas las categorías de la base de datos
        categories = self.db_manager.get_all_categories()
        
        # Crear un diccionario de nombres a IDs y lista de nombres
        self.categories_dict = {c['nombre']: str(c['_id']) for c in categories}
        category_names = list(self.categories_dict.keys())
        
        # Actualizar el combobox
        self.category_combobox['values'] = category_names
        if category_names:
            self.category_combobox.set(category_names[0])

    def get_category_id(self):
        category_name = self.category_combobox.get()
        return self.categories_dict.get(category_name)


    def create_widgets(self):
        # FRAME DE ENTRADA DE DATOS (CREATE/UPDATE)
        input_frame = ttk.LabelFrame(self, text="Detalles del Producto")
        input_frame.pack(padx=10, pady=10, fill="x")

        # Etiquetas y Entradas
        ttk.Label(input_frame, text="Nombre:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.name_entry = ttk.Entry(input_frame)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        ttk.Label(input_frame, text="Descripcion:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.descr_entry = ttk.Entry(input_frame)
        self.descr_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(input_frame, text="Categoría:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.category_combobox = ttk.Combobox(input_frame, state="readonly")
        self.category_combobox.grid(row=2, column=1, padx=5, pady=5, sticky="ew")
        self.load_categories()

        # Botones para gestión de características y variantes
        management_frame = ttk.Frame(self)
        management_frame.pack(padx=10, pady=5, fill="x")
        
        ttk.Button(management_frame, text="Gestionar Características del Producto", 
                  command=self.open_attributes_manager).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(management_frame, text="Gestionar Variantes", 
                  command=self.open_variants_manager).pack(side=tk.LEFT, padx=5)

        # Botones principales
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=2, column=0, columnspan=4, pady=10)
        
        # Comentar o eliminar estas líneas
        # self.create_button = ttk.Button(button_frame, text="Crear Variante", command=self.add_variant)
        # self.create_button.pack(side=tk.LEFT, padx=5)
        # 
        # self.update_button = ttk.Button(button_frame, text="Actualizar", command=self.update_variant, state='disabled')
        # self.update_button.pack(side=tk.LEFT, padx=5)
        # 
        # self.delete_button = ttk.Button(button_frame, text="Eliminar", command=self.remove_variant)
        # self.delete_button.pack(side=tk.LEFT, padx=5)
        # 
        # self.cancel_button = ttk.Button(button_frame, text="Cancelar", command=self.cancel_edit, state='disabled')
        # self.cancel_button.pack(side=tk.LEFT, padx=5)
        self.create_button = ttk.Button(button_frame, text="Crear Producto", command=self.add_product)
        self.create_button.pack(side=tk.LEFT, padx=5)
        
        self.update_button = ttk.Button(button_frame, text="Actualizar", command=self.update_product, state='disabled')
        self.update_button.pack(side=tk.LEFT, padx=5)
        
        self.delete_button = ttk.Button(button_frame, text="Eliminar Seleccionado", command=self.remove_product)
        self.delete_button.pack(side=tk.LEFT, padx=5)
        
        self.cancel_button = ttk.Button(button_frame, text="Cancelar", command=self.cancel_edit, state='disabled')
        self.cancel_button.pack(side=tk.LEFT, padx=5)

        # TREEVIEW para productos (READ)
        self.tree = ttk.Treeview(self, columns=('ID', 'Nombre', 'Descripcion', 'Categoria', 'Variantes'), show='headings')
        self.tree.heading('ID', text='ID')
        self.tree.heading('Nombre', text='Nombre')
        self.tree.heading('Descripcion', text='Descripcion')
        self.tree.heading('Categoria', text='Categoría')
        self.tree.heading('Variantes', text='Variantes')
        
        # Configurar anchos de columnas
        self.tree.column('ID', width=100)
        self.tree.column('Nombre', width=200)
        self.tree.column('Descripcion', width=300)
        self.tree.column('Categoria', width=150)
        self.tree.column('Variantes', width=200)

        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)

    
    def open_attributes_manager(self):
        """Abre la ventana para gestionar características de los productos."""
        AttributesManagerWindow(self, self.db_manager)
    
    def open_variants_manager(self):
        """Abre la ventana para gestionar variantes del producto seleccionado."""
        if not self.selected_id:
            messagebox.showwarning("Advertencia", "Seleccione un producto para gestionar sus variantes.")
            return
        ProductVariantsWindow(self, self.db_manager, self.selected_id)


    def clear_entries(self):
        """Limpia todos los campos del formulario"""
        self.name_entry.delete(0, tk.END)
        self.descr_entry.delete(0, tk.END)

    def set_editing_mode(self, editing):
        """Configura el modo de edición del formulario"""
        self.editing_mode = editing
        if editing:
            self.create_button.config(state='disabled')
            self.update_button.config(state='normal')
            self.cancel_button.config(state='normal')
        else:
            self.create_button.config(state='normal')
            self.update_button.config(state='disabled')
            self.cancel_button.config(state='disabled')
            self.selected_id = None

    def cancel_edit(self):
        """Cancela la edición y limpia el formulario"""
        self.clear_entries()
        self.set_editing_mode(False)

    def on_select(self, event):
        """Maneja la selección de un producto en el Treeview"""
        selected_item = self.tree.focus()
        if selected_item:
            item = self.tree.item(selected_item)
            values = item['values']
            if values:
                self.selected_id = values[0]
                
                # Limpiar y cargar valores básicos
                self.clear_entries()
                self.name_entry.insert(0, values[1])
                self.descr_entry.insert(0, values[2])
                
                # Seleccionar la categoría
                if len(values) > 3 and values[3]:  # Si hay un nombre de categoría
                    self.category_combobox.set(values[3])
                    
                            
                self.set_editing_mode(True)

    def load_products(self):
        """Carga todos los productos en el Treeview"""
        # Limpiar Treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Cargar datos desde MongoDB
        products = self.db_manager.get_all_products()
        categories = {str(c['_id']): c['nombre'] for c in self.db_manager.get_all_categories()}
        
        for p in products:
            # Obtener el nombre de la categoría
            categoria_id = p.get('categoria_id', '')
            nombre_categoria = categories.get(categoria_id, '')
            
            # Obtener información de variantes
            variants = self.db_manager.get_product_variants(str(p['_id']))
            variants_info = f"{len(variants)} variantes" if variants else "Sin variantes"
            
            self.tree.insert('', tk.END, 
                           values=(str(p['_id']), p['nombre'], p['descripcion'],
                                 nombre_categoria, variants_info))

    def get_form_data(self):
        """Recolecta todos los datos del formulario"""
        base_data = {
            'nombre': self.name_entry.get().strip(),
            'descripcion': self.descr_entry.get().strip(),
            'categoria_id': self.get_category_id()
        }
        
        # Validar campos requeridos
        if not base_data['nombre']:
            raise ValueError("Nombre es un campo obligatorio")
            
        return base_data

    def add_product(self):
        """Crea un nuevo producto con sus características"""
        try:
            new_product_data = self.get_form_data()
            self.db_manager.create_product(new_product_data)
            self.clear_entries()
            self.load_products()
            # --- Notificar a OrderCrudFrame que refresque productos ---
            if self.orders_frame is not None:
                self.orders_frame.load_data() # Recarga el combobox de productos
            messagebox.showinfo("Éxito", "Producto creado correctamente")
        except ValueError as e:
            messagebox.showerror("Error de validación", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear el producto: {str(e)}")

    def update_product(self):
        """Actualiza un producto existente y sus características"""
        if self.selected_id:
            try:
                update_data = self.get_form_data()
                self.db_manager.update_product(self.selected_id, update_data)
                self.clear_entries()
                self.set_editing_mode(False)
                self.load_products()
                # --- Notificar a OrderCrudFrame que refresque productos ---
                if self.orders_frame is not None:
                    self.orders_frame.load_data()
                messagebox.showinfo("Éxito", "Producto actualizado correctamente")
            except ValueError as e:
                messagebox.showerror("Error de validación", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo actualizar el producto: {str(e)}")

    def remove_product(self):
        """Elimina un producto seleccionado"""
        selected_item = self.tree.focus()
        if selected_item:
            if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este producto?"):
                try:
                    product_id = self.tree.item(selected_item, 'values')[0]
                    self.db_manager.delete_product(product_id)
                    self.load_products()
                    # --- Notificar a OrderCrudFrame que refresque productos ---
                    if self.orders_frame is not None:
                        self.orders_frame.load_data()
                    messagebox.showinfo("Éxito", "Producto eliminado correctamente")
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo eliminar el producto: {str(e)}")


class AttributesManagerWindow(tk.Toplevel):
    """Ventana para gestionar características/atributos del sistema."""
    
    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.master = parent  # Referencia al frame padre (ProductCrudFrame)
        self.db_manager = db_manager
        self.selected_id = None
        self.editing_mode = False
        
        # Obtener información del producto si hay uno seleccionado
        self.product = None
        if hasattr(parent, 'selected_id') and parent.selected_id:
            self.product = self.db_manager.get_product_by_id(parent.selected_id)
        
        self.title("Gestión de Características")
        self.geometry("800x600")
        
        # Modal
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
        self.load_attributes()
    
    def create_widgets(self):
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        edit_frame = ttk.Labelframe(main_frame, text="Editar característica", padding=10)
        edit_frame.pack(fill="x", padx=10, pady=(0,10))
        ttk.Label(edit_frame, text="Nombre:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.name_entry = ttk.Entry(edit_frame, width=25)
        self.name_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        # Valores solo como lista/array (no entry)
        ttk.Label(edit_frame, text="Valores de la característica:").grid(row=1, column=0, sticky="nw", padx=5, pady=5)
        values_frame = ttk.Frame(edit_frame)
        values_frame.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        self.values_listbox = tk.Listbox(values_frame, height=5, exportselection=False)
        self.values_listbox.pack(fill="x")
        entry_add_frame = ttk.Frame(values_frame)
        entry_add_frame.pack(fill="x", pady=(6,2))
        self.value_entry = ttk.Entry(entry_add_frame, width=14)
        self.value_entry.pack(side=tk.LEFT, padx=(0,4))
        ttk.Button(entry_add_frame, text="➕ Agregar", command=self._add_value).pack(side=tk.LEFT)
        ttk.Button(entry_add_frame, text="🗑️ Eliminar", command=self._remove_value).pack(side=tk.LEFT, padx=(4,0))

        btns_frame = ttk.Frame(edit_frame)
        btns_frame.grid(row=2, column=0, columnspan=2, pady=10)
        self.create_button = ttk.Button(btns_frame, text="Crear", command=self.add_attribute)
        self.create_button.pack(side=tk.LEFT, padx=4)
        self.update_button = ttk.Button(btns_frame, text="Actualizar", command=self.update_attribute, state='disabled')
        self.update_button.pack(side=tk.LEFT, padx=4)
        self.delete_button = ttk.Button(btns_frame, text="Eliminar", command=self.remove_attribute)
        self.delete_button.pack(side=tk.LEFT, padx=4)
        self.cancel_button = ttk.Button(btns_frame, text="Cancelar", command=self.cancel_edit, state='disabled')
        self.cancel_button.pack(side=tk.LEFT, padx=4)
        edit_frame.columnconfigure(1, weight=1)

        table_panel = ttk.Labelframe(main_frame, text="Todas las características", padding=10)
        table_panel.pack(fill="both", expand=True, padx=10, pady=0)
        self.tree = ttk.Treeview(table_panel, columns=('ID', 'Nombre', 'Valores'), show='headings')
        self.tree.heading('ID', text='ID')
        self.tree.heading('Nombre', text='Nombre')
        self.tree.heading('Valores', text='Valores')
        self.tree.column('ID', width=80, stretch=tk.NO)
        self.tree.column('Nombre', width=150)
        self.tree.column('Valores', width=230)
        self.tree.pack(fill='both', expand=True)
        # Activar selección para habilitar edición (Actualizar / Cancelar)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)

    def _add_value(self):
        value = self.value_entry.get().strip()
        all_listbox = set(self.values_listbox.get(0, tk.END))
        if value and value not in all_listbox:
            self.values_listbox.insert(tk.END, value)
        self.value_entry.delete(0, tk.END)

    def _remove_value(self):
        selection = self.values_listbox.curselection()
        if selection:
            self.values_listbox.delete(selection)

    def get_form_data(self):
        box_vals = [v.strip() for v in self.values_listbox.get(0, tk.END) if v.strip()]
        print('DEBUG FINAL (UI): nombre:', self.name_entry.get(), '| valores:', box_vals)
        data = {
            'nombre': self.name_entry.get().strip(),
            'valores': box_vals
        }
        if not data['nombre']:
            raise ValueError('Nombre es un campo obligatorio')
        if not data['valores']:
            raise ValueError('Debe ingresar al menos un valor')
        return data

    def clear_entries(self):
        self.name_entry.delete(0, tk.END)
        self.value_entry.delete(0, tk.END)
        self.values_listbox.delete(0, tk.END)

    def load_attributes(self):
        """Carga todas las características en el Treeview"""
        # Limpiar Treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Cargar datos desde MongoDB
        attributes = self.db_manager.get_all_attributes()
        
        for attr in attributes:
            values_str = ", ".join(attr.get('valores', []))
            self.tree.insert('', tk.END, values=(str(attr['_id']), attr['nombre'], values_str))

    def on_select(self, event):
        """Maneja la selección de una característica en el Treeview"""
        selected_item = self.tree.focus()
        if selected_item:
            item = self.tree.item(selected_item)
            values = item['values']
            if values:
                self.selected_id = values[0]
                
                # Limpiar y cargar valores
                self.clear_entries()
                self.name_entry.insert(0, values[1])
                
                # Cargar valores en la listbox
                # Asumimos que values[2] es un string de valores separados por coma
                valores = [v.strip() for v in values[2].split(',') if v.strip()]
                unique_val = sorted(set(valores))
                for valor in unique_val:
                    self.values_listbox.insert(tk.END, valor)
                
                self.set_editing_mode(True)
        else:
            # Si se deselecciona, limpiar y salir del modo de edición
            self.cancel_edit()
    
    # def on_select(self, event):
    #     """Maneja la selección de una característica en el Treeview"""
    #     selected_item = self.tree.focus()
    #     if selected_item:
    #         item = self.tree.item(selected_item)
    #         values = item['values']
    #         if values:
    #             self.selected_id = values[0]
                
    #             # Limpiar y cargar valores
    #             self.clear_entries()
    #             self.name_entry.insert(0, values[1])
                
    #             # Cargar valores en la listbox
    #             valores = [v.strip() for v in values[2].split(',') if v.strip()]
    #             unique_val = sorted(set(valores))
    #             for valor in unique_val:
    #                 self.values_listbox.insert(tk.END, valor)
                
    #             self.set_editing_mode(True)

    def clear_entries(self):
        """Limpia todos los campos del formulario"""
        self.name_entry.delete(0, tk.END)
        self.value_entry.delete(0, tk.END)
        self.values_listbox.delete(0, tk.END)

    def set_editing_mode(self, editing):
        """Configura el modo de edición del formulario"""
        self.editing_mode = editing
        if editing:
            self.create_button.config(state='disabled')
            self.update_button.config(state='normal')
            self.cancel_button.config(state='normal')
        else:
            self.create_button.config(state='normal')
            self.update_button.config(state='disabled')
            self.cancel_button.config(state='disabled')
            self.selected_id = None
    
    def cancel_edit(self):
        """Cancela la edición y limpia el formulario"""
        self.clear_entries()
        self.set_editing_mode(False)
    
    # def get_form_data(self):
    #     """Recolecta todos los datos del formulario"""
    #     data = {
    #         'nombre': self.name_entry.get().strip()
    #     }
        
    #     # Validar campos requeridos
    #     if not data['nombre']:
    #         raise ValueError("Nombre es un campo obligatorio")
            
    #    return data
    
    def add_attribute(self):
        """Crea una nueva característica"""
        try:
            attribute_data = self.get_form_data()
            print('DEBUG creando atributo:', attribute_data) # debug clave
            self.db_manager.create_attribute(attribute_data)
            self.clear_entries()
            self.load_attributes()
            messagebox.showinfo("Éxito", "Característica creada correctamente")
        except ValueError as e:
            messagebox.showerror("Error de validación", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear la característica: {str(e)}")
    
    def update_attribute(self):
        """Actualiza una característica existente"""
        if self.selected_id:
            try:
                update_data = self.get_form_data()
                print('DEBUG actualizando atributo:', update_data) # debug clave
                self.db_manager.update_attribute(self.selected_id, update_data)
                self.clear_entries()
                self.set_editing_mode(False)
                self.load_attributes()
                messagebox.showinfo("Éxito", "Característica actualizada correctamente")
            except ValueError as e:
                messagebox.showerror("Error de validación", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo actualizar la característica: {str(e)}")
    
    def remove_attribute(self):
        """Elimina una característica seleccionada"""
        selected_item = self.tree.focus()
        if selected_item:
            if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar esta característica?\nEsto podría afectar a las variantes de productos que la utilizan."):
                try:
                    attribute_id = self.tree.item(selected_item, 'values')[0]
                    self.db_manager.delete_attribute(attribute_id)
                    self.load_attributes()
                    messagebox.showinfo("Éxito", "Característica eliminada correctamente")
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo eliminar la característica: {str(e)}")

class ProductVariantsWindow(tk.Toplevel):
    """Ventana para gestionar variantes de un producto específico."""
    
    def __init__(self, parent, db_manager, product_id):
        super().__init__(parent)
        self.master = parent  # Referencia al frame padre (ProductCrudFrame)
        self.db_manager = db_manager
        self.product_id = product_id
        self.selected_id = None
        self.editing_mode = False
        self.current_characteristics = {}
        self.attribute_values_map = {}
        
        # Obtener información del producto
        self.product = self.db_manager.get_product_by_id(product_id)
        
        self.title(f"Gestión de Variantes - {self.product['nombre']}")
        self.geometry("800x600")
        
        # Modal
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
        self.load_variants()
    
    def create_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Información del producto
        info_frame = ttk.LabelFrame(main_frame, text="Información del Producto")
        info_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(info_frame, text=f"Producto: {self.product['nombre']}").pack(anchor="w", padx=5, pady=2)
        ttk.Label(info_frame, text=f"Descripción: {self.product.get('descripcion', 'Sin descripción')}").pack(anchor="w", padx=5, pady=2)
        
        # Frame de entrada de datos
        input_frame = ttk.LabelFrame(main_frame, text="Detalles de la Variante")
        input_frame.pack(fill="x", padx=5, pady=5)
        
        # SKU de la variante
        ttk.Label(input_frame, text="SKU:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.sku_entry = ttk.Entry(input_frame, width=20)
        self.sku_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        # Precio de la variante
        ttk.Label(input_frame, text="Precio:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.price_entry = ttk.Entry(input_frame, width=20)
        self.price_entry.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        
        # Stock de la variante
        ttk.Label(input_frame, text="Stock:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.stock_entry = ttk.Entry(input_frame, width=20)
        self.stock_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        
        # Frame para características dinámicas
        char_frame = ttk.LabelFrame(input_frame, text="Características de la Variante")
        char_frame.grid(row=3, column=0, columnspan=4, padx=5, pady=5, sticky="ew")
        
        # (Se elimina el bloque de 'Valores de la Característica' ya que se gestiona arriba)
        
        selection_frame = ttk.Frame(input_frame)
        selection_frame.grid(row=2, column=0, columnspan=4, sticky="ew")
        # Controles para escoger característica y valor
        ttk.Label(selection_frame, text="Característica:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.characteristic_combo = ttk.Combobox(selection_frame, state="readonly", width=22)
        self.characteristic_combo.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self.characteristic_combo.bind('<<ComboboxSelected>>', self.on_characteristic_selected)

        ttk.Label(selection_frame, text="Valor:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.value_combo = ttk.Combobox(selection_frame, state="readonly", width=22)
        self.value_combo.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        self.value_combo.bind('<<ComboboxSelected>>', self.on_value_selected)

        ttk.Button(selection_frame, text="Añadir", command=self.add_characteristic).grid(row=0, column=4, padx=5, pady=5)
        
        # Tabla de características seleccionadas
        self.selected_chars_tree = ttk.Treeview(char_frame, columns=('Característica', 'Valor'), show='headings', height=4)
        self.selected_chars_tree.heading('Característica', text='Característica')
        self.selected_chars_tree.heading('Valor', text='Valor')
        self.selected_chars_tree.column('Característica', width=200)
        self.selected_chars_tree.column('Valor', width=200)
        self.selected_chars_tree.pack(fill="x", padx=5, pady=5)
        self.selected_chars_tree.bind('<Double-1>', self.remove_selected_characteristic)
        
        # Diccionario para almacenar las características seleccionadas
        self.selected_characteristics = {}
        # Diccionario para almacenar los valores disponibles por característica
        self.characteristic_values = {}
        
        # Frame para botones CRUD de variantes
        crud_frame = ttk.LabelFrame(main_frame, text="Gestión de Variantes")
        crud_frame.pack(fill="x", padx=5, pady=5)
        
        # Botones CRUD
        self.create_button = ttk.Button(crud_frame, text="➕ Crear Variante", 
                  command=self.add_variant)
        self.create_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        self.update_button = ttk.Button(crud_frame, text="✏️ Actualizar", 
                  command=self.update_variant, state='disabled')
        self.update_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        self.delete_button = ttk.Button(crud_frame, text="🗑️ Eliminar", 
                  command=self.remove_variant, state='disabled')
        self.delete_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        self.cancel_button = ttk.Button(crud_frame, text="❌ Cancelar", 
                  command=self.cancel_edit, state='disabled')
        self.cancel_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Treeview para mostrar variantes
        tree_frame = ttk.LabelFrame(main_frame, text="Lista de Variantes")
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.tree = ttk.Treeview(tree_frame, columns=('ID', 'SKU', 'Precio', 'Stock', 'Características'), show='headings')
        self.tree.heading('ID', text='ID')
        self.tree.heading('SKU', text='SKU')
        self.tree.heading('Precio', text='Precio')
        self.tree.heading('Stock', text='Stock')
        self.tree.heading('Características', text='Características')
        
        self.tree.column('ID', width=80, stretch=tk.NO)
        self.tree.column('SKU', width=120)
        self.tree.column('Precio', width=100)
        self.tree.column('Stock', width=100)
        self.tree.column('Características', width=300)
        
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        
        # Cargar datos después de crear todos los widgets
        self.refresh_characteristics()
        self.load_variants()
    
    def load_variants(self):
        """Carga todas las variantes del producto en el Treeview"""
        # Verificar que el treeview existe
        if not hasattr(self, 'tree'):
            return
            
        # Limpiar Treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Cargar datos desde MongoDB
        variants = self.db_manager.get_product_variants(self.product_id)
        
        for v in variants:
            # Formatear características para mostrar
            chars_info = ""
            for k, val in v.items():
                if k not in ['_id', 'producto_id', 'sku', 'precio', 'stock']:
                    chars_info += f"{k}: {val}, "
            
            if chars_info:
                chars_info = chars_info[:-2]  # Quitar la última coma y espacio
            
            self.tree.insert('', tk.END, 
                           values=(str(v['_id']), v['sku'], v['precio'], 
                                 v['stock'], chars_info))
    
    def refresh_characteristics(self):
        """Actualiza la lista de características disponibles"""
        # Cargar todas las características disponibles
        attributes = self.db_manager.get_all_attributes()
        
        if not attributes:
            self.characteristic_combo['values'] = ["No hay características disponibles"]
            self.characteristic_combo.set("No hay características disponibles")
            return
        
        # Cargar características en el combobox
        characteristic_names = [attr['nombre'] for attr in attributes]
        # Mapear valores disponibles por característica desde la colección de atributos
        self.attribute_values_map = {attr['nombre']: list(attr.get('valores', [])) for attr in attributes}
        self.characteristic_combo['values'] = characteristic_names
        # Limpiar combo de valores hasta que se seleccione una característica
        self.value_combo['values'] = []
        self.value_combo.set("")
    
    def load_characteristic_values(self):
        """Carga los valores disponibles para cada característica desde todas las variantes del sistema"""
        self.characteristic_values = {}
        
        # Obtener todas las variantes de todos los productos del sistema
        all_variants = []
        
        # Obtener todos los productos
        all_products = self.db_manager.get_all_products()
        
        # Para cada producto, obtener sus variantes
        for product in all_products:
            product_variants = self.db_manager.get_product_variants(str(product['_id']))
            all_variants.extend(product_variants)
        
        for variant in all_variants:
            for key, value in variant.items():
                if key not in ['_id', 'producto_id', 'sku', 'precio', 'stock']:
                    if key not in self.characteristic_values:
                        self.characteristic_values[key] = set()
                    self.characteristic_values[key].add(str(value))
        
        # Convertir sets a listas ordenadas
        for key in self.characteristic_values:
            self.characteristic_values[key] = sorted(list(self.characteristic_values[key]))
        
    
    def on_characteristic_selected(self, event):
        """Maneja la selección de una característica"""
        selected_char = self.characteristic_combo.get()
        
        if selected_char and selected_char != "No hay características disponibles":
            # Cargar valores desde la colección de atributos
            values = self.attribute_values_map.get(selected_char, [])
            self.value_combo['values'] = values
            if values:
                self.value_combo.set(values[0])
            else:
                self.value_combo.set("")
    
    def on_value_selected(self, event):
        """Maneja la selección de un valor"""
        pass  # Se maneja en add_characteristic
    
    def add_characteristic(self):
        """Añade una característica seleccionada a la lista"""
        char_name = self.characteristic_combo.get()
        char_value = self.value_combo.get()
        
        if not char_name or char_name == "No hay características disponibles":
            messagebox.showwarning("Advertencia", "Seleccione una característica")
            return
        
        if not char_value:
            messagebox.showwarning("Advertencia", "Seleccione un valor")
            return
        
        # Añadir a la lista de características seleccionadas
        self.selected_characteristics[char_name] = char_value
        
        # Actualizar la tabla
        self.update_selected_characteristics_table()
    
    def update_selected_characteristics_table(self):
        """Actualiza la tabla de características seleccionadas"""
        # Limpiar tabla
        for item in self.selected_chars_tree.get_children():
            self.selected_chars_tree.delete(item)
        
        # Añadir características seleccionadas
        for char_name, char_value in self.selected_characteristics.items():
            self.selected_chars_tree.insert('', tk.END, values=(char_name, char_value))
    
    def remove_selected_characteristic(self, event):
        """Elimina una característica seleccionada al hacer doble clic"""
        selected_item = self.selected_chars_tree.focus()
        if selected_item:
            values = self.selected_chars_tree.item(selected_item, 'values')
            if values:
                char_name = values[0]
                if char_name in self.selected_characteristics:
                    del self.selected_characteristics[char_name]
                    self.update_selected_characteristics_table()
    
    
    def clear_entries(self):
        """Limpia todos los campos del formulario"""
        self.sku_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)
        self.stock_entry.delete(0, tk.END)
        
        # Limpiar características seleccionadas
        self.selected_characteristics.clear()
        self.characteristic_combo.set("")
        self.value_combo.set("")
        
        # Actualizar tabla de características seleccionadas
        self.update_selected_characteristics_table()
    
    def set_editing_mode(self, editing):
        """Configura el modo de edición de los botones"""
        if editing:
            self.create_button.config(state='disabled')
            self.update_button.config(state='normal')
            self.delete_button.config(state='normal')
            self.cancel_button.config(state='normal')
        else:
            self.create_button.config(state='normal')
            self.update_button.config(state='disabled')
            self.delete_button.config(state='disabled')
            self.cancel_button.config(state='disabled')
    
    def cancel_edit(self):
        """Cancela la edición y limpia el formulario"""
        self.clear_entries()
        self.set_editing_mode(False)
        self.selected_id = None
    
    def on_select(self, event):
        """Maneja la selección de una variante en el Treeview"""
        selected_item = self.tree.focus()
        if selected_item:
            item = self.tree.item(selected_item)
            values = item['values']
            if values:
                self.selected_id = values[0]
                
                # Limpiar y cargar valores básicos
                self.clear_entries()
                self.sku_entry.insert(0, values[1])
                self.price_entry.insert(0, values[2])
                self.stock_entry.insert(0, values[3])
                
                # Cargar características seleccionadas
                # Obtener todas las variantes del producto y buscar la seleccionada
                variants = self.db_manager.get_product_variants(self.product_id)
                variant = None
                for v in variants:
                    if str(v['_id']) == self.selected_id:
                        variant = v
                        break
                
                if variant:
                    self.selected_characteristics.clear()
                    for key, value in variant.items():
                        if key not in ['_id', 'producto_id', 'sku', 'precio', 'stock']:
                            self.selected_characteristics[key] = str(value)
                    
                    # Actualizar tabla de características seleccionadas
                    self.update_selected_characteristics_table()
                
                # Activar modo de edición
                self.set_editing_mode(True)
        else:
            # Si no hay selección, desactivar modo de edición
            self.set_editing_mode(False)
            self.selected_id = None
    
    def get_form_data(self):
        """Recolecta todos los datos del formulario"""
        data = {
            'producto_id': self.product_id,
            'sku': self.sku_entry.get().strip(),
            'precio': self.price_entry.get().strip(),
            'stock': self.stock_entry.get().strip()
        }
        
        # Validar campos requeridos
        if not data['sku']:
            raise ValueError("SKU es un campo obligatorio")
        if not data['precio']:
            raise ValueError("Precio es un campo obligatorio")
        if not data['stock']:
            raise ValueError("Stock es un campo obligatorio")

        # Validaciones numéricas
        try:
            data['precio'] = float(data['precio'])
        except ValueError:
            raise ValueError("Precio debe ser un número válido")
        try:
            data['stock'] = int(data['stock'])
        except ValueError:
            raise ValueError("Stock debe ser un entero válido")
        
        # Añadir características seleccionadas
        data.update(self.selected_characteristics)
        
        # Mostrar resumen de características en el mensaje de validación
        if self.selected_characteristics:
            selected_list = [f"{name}: {value}" for name, value in self.selected_characteristics.items()]
            print(f"Características seleccionadas: {', '.join(selected_list)}")
        
        return data
    
    def add_variant(self):
        """Crea una nueva variante"""
        try:
            variant_data = self.get_form_data()
            self.db_manager.create_product_variant(variant_data)
            self.clear_entries()
            self.set_editing_mode(False)
            self.selected_id = None
            self.load_variants()
            self.master.load_products()  # Actualizar la lista de productos en el frame principal
            # Notificar al frame de pedidos para refrescar los ítems disponibles
            if getattr(self.master, 'orders_frame', None) is not None:
                self.master.orders_frame.load_data()
            messagebox.showinfo("Éxito", "Variante creada correctamente")
        except ValueError as e:
            messagebox.showerror("Error de validación", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear la variante: {str(e)}")
    
    def update_variant(self):
        """Actualiza una variante existente"""
        if self.selected_id:
            try:
                update_data = self.get_form_data()
                self.db_manager.update_product_variant(self.selected_id, update_data)
                self.clear_entries()
                self.set_editing_mode(False)
                self.selected_id = None
                self.load_variants()
                self.master.load_products()  # Actualizar la lista de productos en el frame principal
                # Notificar al frame de pedidos para refrescar los ítems disponibles
                if getattr(self.master, 'orders_frame', None) is not None:
                    self.master.orders_frame.load_data()
                messagebox.showinfo("Éxito", "Variante actualizada correctamente")
            except ValueError as e:
                messagebox.showerror("Error de validación", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo actualizar la variante: {str(e)}")
    
    def remove_variant(self):
        """Elimina una variante seleccionada"""
        selected_item = self.tree.focus()
        if selected_item:
            if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar esta variante?"):
                try:
                    variant_id = self.tree.item(selected_item, 'values')[0]
                    self.db_manager.delete_product_variant(variant_id)
                    self.clear_entries()
                    self.set_editing_mode(False)
                    self.selected_id = None
                    self.load_variants()
                    self.master.load_products()  # Actualizar la lista de productos en el frame principal
                    # Notificar al frame de pedidos para refrescar los ítems disponibles
                    if getattr(self.master, 'orders_frame', None) is not None:
                        self.master.orders_frame.load_data()
                    messagebox.showinfo("Éxito", "Variante eliminada correctamente")
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo eliminar la variante: {str(e)}")

    # (Se eliminan los métodos de gestión de valores locales)
