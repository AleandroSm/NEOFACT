import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

class CustomerCrudFrame(ttk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.db_manager = db_manager
        self.selected_id = None 
        self.editing_mode = False
        
        self.create_widgets()
        self.load_customers()

    def create_widgets(self):
        # FRAME DE ENTRADA DE DATOS
        input_frame = ttk.LabelFrame(self, text="Detalles del Cliente")
        input_frame.pack(padx=10, pady=10, fill="x")

        # Entradas
        self.labels = ['Nombre Completo:', 'Email:', 'Teléfono:']
        self.entries = {}
        for i, label_text in enumerate(self.labels):
            ttk.Label(input_frame, text=label_text).grid(row=i, column=0, padx=5, pady=5, sticky="w")
            entry = ttk.Entry(input_frame, width=40)
            entry.grid(row=i, column=1, padx=5, pady=5, sticky="ew")
            self.entries[label_text.replace(':', '').lower().replace(' ', '_')] = entry
            
        # Botones de CRUD
        self.create_button = ttk.Button(input_frame, text="Crear Cliente", command=self.add_customer)
        self.create_button.grid(row=3, column=0, padx=5, pady=10)
        
        self.update_button = ttk.Button(input_frame, text="Actualizar", command=self.update_customer, state='disabled')
        self.update_button.grid(row=3, column=1, padx=5, pady=10)
        
        self.delete_button = ttk.Button(input_frame, text="Eliminar", command=self.remove_customer)
        self.delete_button.grid(row=3, column=2, padx=5, pady=10)
        
        self.cancel_button = ttk.Button(input_frame, text="Cancelar", command=self.cancel_edit, state='disabled')
        self.cancel_button.grid(row=3, column=3, padx=5, pady=10)

        # Botón para la gestión de datos fiscales
        ttk.Button(input_frame, text="Gestionar Datos Fiscales", command=self.open_fiscal_data_manager).grid(row=4, column=0, columnspan=4, pady=5)


        # TREEVIEW (READ)
        self.tree = ttk.Treeview(self, columns=('ID', 'Nombre', 'Email', 'Teléfono', 'RFC', 'Registro'), show='headings')
        self.tree.heading('ID', text='ID')
        self.tree.column('ID', width=120, stretch=tk.NO)
        self.tree.heading('Nombre', text='Nombre Completo')
        self.tree.column('Nombre', width=200)
        self.tree.heading('Email', text='Email')
        self.tree.column('Email', width=150)
        self.tree.heading('Teléfono', text='Teléfono')
        self.tree.column('Teléfono', width=100)
        self.tree.heading('RFC', text='RFC')
        self.tree.column('RFC', width=130)
        self.tree.heading('Registro', text='Fecha Reg.')
        self.tree.column('Registro', width=100)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)


    # --- Métodos de Lógica ---

    def clear_entries(self):
        """Limpia todas las entradas del formulario"""
        for entry in self.entries.values():
            entry.delete(0, tk.END)
            entry.set('') if isinstance(entry, ttk.Combobox) else None

    def set_editing_mode(self, editing):
        self.editing_mode = editing
        state = 'normal' if editing else 'disabled'
        self.create_button.config(state='disabled' if editing else 'normal')
        self.update_button.config(state=state)
        self.cancel_button.config(state=state)
        self.selected_id = None if not editing else self.selected_id

    def cancel_edit(self):
        """Cancela la edición y limpia el formulario"""
        self.clear_entries()
        self.set_editing_mode(False)
        self.selected_id = None
        for item in self.tree.selection():
            self.tree.selection_remove(item)
        self.tree.focus('')  # Quita el foco del ítem seleccionado

    def on_select(self, event):
        selected_item = self.tree.focus()
        if selected_item:
            values = self.tree.item(selected_item)['values']
            if values:
                self.selected_id = values[0]
                self.clear_entries()
                
                # Cargar datos en los Entry widgets
                self.entries['nombre_completo'].insert(0, values[1])
                self.entries['email'].insert(0, values[3])
                self.entries['teléfono'].insert(0, values[4])

                self.set_editing_mode(True)

    def load_customers(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        customers = self.db_manager.get_all_customers()
        
        for c in customers:
            # Formatear la fecha para que sea legible
            reg_date = c.get('fecha_registro').strftime('%Y-%m-%d') if c.get('fecha_registro') else ''
            
            # Obtener el primer RFC de los datos fiscales si existe
            datos_fiscales = c.get('datos_fiscales', [])
            rfc = datos_fiscales[0].get('rfc', '') if datos_fiscales else ''
            
            self.tree.insert('', tk.END, 
                             values=(str(c['_id']), 
                                    c.get('nombre_completo', ''), 
                                    c.get('email', ''), 
                                    c.get('telefono', ''),
                                    rfc,
                                    reg_date))

    def get_form_data(self):
        return {
            'nombre_completo': self.entries['nombre_completo'].get(),
            'email': self.entries['email'].get(),
            'telefono': self.entries['teléfono'].get(),
        }

    def add_customer(self):
        data = self.get_form_data()

        self.db_manager.create_customer(data)
        self.clear_entries()
        self.load_customers()

    def update_customer(self):
        if self.selected_id:
            update_data = self.get_form_data()
            self.db_manager.update_customer(self.selected_id, update_data)
            self.cancel_edit()
            self.load_customers()

    def remove_customer(self):
        selected_item = self.tree.focus()
        if selected_item:
            customer_id = self.tree.item(selected_item, 'values')[0]
            self.db_manager.delete_customer(customer_id)
            self.cancel_edit()
            self.load_customers()

    def open_fiscal_data_manager(self):
        # Abre la ventana de gestión de datos fiscales
        if self.selected_id:
            FiscalDataManagerWindow(self.master, self.db_manager, self.selected_id)
        else:
            messagebox.showwarning("Advertencia", "Selecciona un cliente para gestionar sus datos fiscales.")


# customer_crud.py (Añadir esta clase al archivo)

class FiscalDataManagerWindow(tk.Toplevel):
    def __init__(self, parent, db_manager, customer_id):
        super().__init__(parent)
        self.db_manager = db_manager
        self.customer_id = customer_id
        self.selected_index = None
        self.editing_mode = False
        self.title(f"Gestionar Datos Fiscales del Cliente: {customer_id}")
        self.geometry("800x600")
        
        # Bloquear la ventana principal (Modal)
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
        self.load_fiscal_data()

    def create_widgets(self):
        # Frame de Entrada de Datos Fiscales
        input_frame = ttk.LabelFrame(self, text="Detalles Fiscales")
        input_frame.pack(padx=10, pady=10, fill="x")

        # Entradas
        labels = ['RFC:', 'Calle:', 'Ciudad:', 'Código Postal:', 'País:']
        self.fiscal_entries = {}
        
        # Entradas
        for i, text in enumerate(labels):
            ttk.Label(input_frame, text=text).grid(row=i, column=0, padx=5, pady=2, sticky="w")
            if text == 'RFC:':
                entry = ttk.Entry(input_frame, width=20)  # RFC más corto
            else:
                entry = ttk.Entry(input_frame)
            entry.grid(row=i, column=1, padx=5, pady=2, sticky="ew")
            self.fiscal_entries[text.split(':')[0].lower().replace(' ', '_')] = entry
        
        input_frame.grid_columnconfigure(1, weight=1)

        # Frame de botones
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=len(labels) + 1, column=0, columnspan=2, pady=10)

        self.create_button = ttk.Button(button_frame, text="Añadir Datos Fiscales", command=self.add_fiscal_data)
        self.create_button.pack(side=tk.LEFT, padx=5)
        
        self.update_button = ttk.Button(button_frame, text="Actualizar", command=self.update_fiscal_data, state='disabled')
        self.update_button.pack(side=tk.LEFT, padx=5)
        
        self.delete_button = ttk.Button(button_frame, text="Eliminar", command=self.remove_fiscal_data)
        self.delete_button.pack(side=tk.LEFT, padx=5)
        
        self.cancel_button = ttk.Button(button_frame, text="Cancelar", command=self.cancel_edit, state='disabled')
        self.cancel_button.pack(side=tk.LEFT, padx=5)

        # Treeview para mostrar datos fiscales
        self.tree = ttk.Treeview(self, columns=('RFC', 'Ciudad', 'CP', 'Pais'), show='headings')
        self.tree.heading('RFC', text='RFC')
        self.tree.heading('Ciudad', text='Ciudad')
        self.tree.heading('CP', text='C.P.')
        self.tree.heading('Pais', text='País')
        
        # Ajustar anchos de columnas
        self.tree.column('RFC', width=120)
        self.tree.column('Ciudad', width=150)
        self.tree.column('CP', width=80)
        self.tree.column('Pais', width=150)
            
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)

    def load_fiscal_data(self):
        """Carga los datos fiscales del cliente en el Treeview"""
        # Limpiar Treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Obtener datos fiscales del cliente usando el MongoManager
        self.fiscal_data = self.db_manager.get_customer_fiscal_data(self.customer_id)
        
        for data in self.fiscal_data:
            self.tree.insert('', tk.END, 
                           values=(
                               data.get('rfc', ''),
                               data.get('ciudad', ''),
                               data.get('codigo_postal', ''),
                               data.get('pais', '')
                           ),
                           tags=(str(self.fiscal_data.index(data)),))  # Usamos el índice como tag

    def clear_entries(self):
        """Limpia todas las entradas del formulario"""
        for entry in self.fiscal_entries.values():
            entry.delete(0, 'end')  # Usar 'end' en lugar de tk.END
            entry.set('') if isinstance(entry, ttk.Combobox) else None

    def set_editing_mode(self, editing):
        """Configura el estado de los botones según el modo de edición"""
        self.editing_mode = editing
        state = 'normal' if editing else 'disabled'
        self.create_button.config(state='disabled' if editing else 'normal')
        self.update_button.config(state=state)
        self.cancel_button.config(state=state)
        self.selected_index = None if not editing else self.selected_index

    def cancel_edit(self):
        """Cancela la edición actual"""
        self.clear_entries()
        self.set_editing_mode(False)
        self.selected_index = None
        for item in self.tree.selection():
            self.tree.selection_remove(item)
        self.tree.focus('')  # Quita el foco del ítem seleccionado
        self.tree.selection_set('')  # Limpia la selección

    def on_select(self, event):
        """Maneja la selección de datos fiscales en el Treeview"""
        selected_item = self.tree.focus()
        if selected_item:
            # Obtener el índice del registro fiscal seleccionado
            self.selected_index = int(self.tree.item(selected_item, 'tags')[0])
            fiscal_data = self.fiscal_data[self.selected_index]
            
            # Limpiar y cargar datos en el formulario
            self.clear_entries()
            self.fiscal_entries['rfc'].insert(0, fiscal_data.get('rfc', ''))
            self.fiscal_entries['calle'].insert(0, fiscal_data.get('calle', ''))
            self.fiscal_entries['ciudad'].insert(0, fiscal_data.get('ciudad', ''))
            self.fiscal_entries['código_postal'].insert(0, fiscal_data.get('codigo_postal', ''))
            self.fiscal_entries['país'].insert(0, fiscal_data.get('pais', ''))
            
            self.set_editing_mode(True)

    def get_fiscal_form_data(self):
        """Recolecta los datos fiscales del formulario"""
        return {
            'rfc': self.fiscal_entries['rfc'].get().upper(),
            'calle': self.fiscal_entries['calle'].get(),
            'ciudad': self.fiscal_entries['ciudad'].get(),
            'codigo_postal': self.fiscal_entries['código_postal'].get(),
            'pais': self.fiscal_entries['país'].get()
        }

    def validate_fiscal_data(self, fiscal_data):
        """Valida los datos fiscales"""
        if not fiscal_data['rfc']:
            messagebox.showerror("Error", "El RFC es obligatorio.")
            return False
        if len(fiscal_data['rfc']) not in [12, 13]:  # RFC persona moral (12) o física (13)
            messagebox.showerror("Error", "El RFC debe tener 12 o 13 caracteres.")
            return False
        if not fiscal_data['ciudad'] or not fiscal_data['pais']:
            messagebox.showerror("Error", "La ciudad y el país son obligatorios.")
            return False
        return True

    def add_fiscal_data(self):
        """Añade nuevos datos fiscales"""
        fiscal_data = self.get_fiscal_form_data()
        
        if not self.validate_fiscal_data(fiscal_data):
            return

        try:
            self.db_manager.add_customer_fiscal_data(self.customer_id, fiscal_data)
            self.load_fiscal_data()
            self.clear_entries()
            messagebox.showinfo("Éxito", "Datos fiscales añadidos correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al añadir los datos fiscales: {str(e)}")

    def update_fiscal_data(self):
        """Actualiza datos fiscales existentes"""
        if self.selected_index is None:
            return
            
        fiscal_data = self.get_fiscal_form_data()
        
        if not self.validate_fiscal_data(fiscal_data):
            return

        try:
            self.db_manager.update_customer_fiscal_data(self.customer_id, self.selected_index, fiscal_data)
            self.load_fiscal_data()
            self.cancel_edit()
            messagebox.showinfo("Éxito", "Datos fiscales actualizados correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar los datos fiscales: {str(e)}")

    def remove_fiscal_data(self):
        """Elimina datos fiscales seleccionados"""
        if not self.tree.selection():
            messagebox.showwarning("Advertencia", "Por favor, selecciona un registro fiscal para eliminar.")
            return
            
        if messagebox.askyesno("Confirmar", "¿Estás seguro de que quieres eliminar estos datos fiscales?"):
            try:
                self.db_manager.remove_customer_fiscal_data(self.customer_id, self.selected_index)
                self.load_fiscal_data()
                self.cancel_edit()
                messagebox.showinfo("Éxito", "Datos fiscales eliminados correctamente.")
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar los datos fiscales: {str(e)}")

