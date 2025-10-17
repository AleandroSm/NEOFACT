import tkinter as tk
from tkinter import ttk

class CategoryCrudFrame(ttk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.db_manager = db_manager
        self.selected_id = None 
        self.editing_mode = False
        self.products_frame = None  # Referencia al frame de productos
        
        self.create_widgets()
        self.load_categories()
        
    def set_products_frame(self, products_frame):
        """Establece la referencia al frame de productos"""
        self.products_frame = products_frame

    def create_widgets(self):
        input_frame = ttk.LabelFrame(self, text="Detalles de Categoría")
        input_frame.pack(padx=10, pady=10, fill="x")

        # Entradas
        ttk.Label(input_frame, text="Nombre:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.name_entry = ttk.Entry(input_frame)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        ttk.Label(input_frame, text="Descripción:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.descr_entry = ttk.Entry(input_frame)
        self.descr_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # Botones
        self.create_button = ttk.Button(input_frame, text="Crear Categoria", command=self.add_category)
        self.create_button.grid(row=11, column=0, padx=5, pady=10)
        
        self.update_button = ttk.Button(input_frame, text="Actualizar", command=self.update_category, state='disabled')
        self.update_button.grid(row=11, column=1, padx=5, pady=10)
        
        self.delete_button = ttk.Button(input_frame, text="Eliminar Seleccionado", command=self.remove_category)
        self.delete_button.grid(row=11, column=2, padx=5, pady=10)
        
        self.cancel_button = ttk.Button(input_frame, text="Cancelar", command=self.cancel_edit, state='disabled')
        self.cancel_button.grid(row=11, column=3, padx=5, pady=10)


        # TREEVIEW
        self.tree = ttk.Treeview(self, columns=('ID', 'Nombre', 'Descripción'), show='headings')
        self.tree.heading('ID', text='ID')
        self.tree.heading('Nombre', text='Nombre')
        self.tree.heading('Descripción', text='Descripción')
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        # Vincular el evento de selección
        self.tree.bind('<<TreeviewSelect>>', self.on_select)

    def clear_entries(self):
        self.name_entry.delete(0, tk.END)
        self.descr_entry.delete(0, tk.END)

    def set_editing_mode(self, editing):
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
        self.clear_entries()
        self.set_editing_mode(False)

    def on_select(self, event):
        selected_item = self.tree.focus()
        if selected_item:
            item = self.tree.item(selected_item)
            values = item['values']
            if values:
                self.selected_id = values[0]
                
                self.name_entry.delete(0, tk.END)
                self.name_entry.insert(0, values[1])
                
                self.descr_entry.delete(0, tk.END)
                self.descr_entry.insert(0, values[2])
                
                self.set_editing_mode(True)

    def load_categories(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        categories = self.db_manager.get_all_categories()
        
        for c in categories:
           self.tree.insert('', tk.END, 
                values=(str(c['_id']), c['nombre'], c['descripcion']))

    def get_form_data(self):
        return {
            'nombre': self.name_entry.get(),
            'descripcion': self.descr_entry.get()
        }

    def add_category(self):
        new_category_data = {
            'nombre': self.name_entry.get(),
            'descripcion': self.descr_entry.get()
        }
        self.db_manager.create_category(new_category_data)
        self.clear_entries()
        self.load_categories()
        # Notificar al frame de productos
        if self.products_frame:
            self.products_frame.refresh_categories()

    def update_category(self):
        if self.selected_id:
            update_data = self.get_form_data()
            self.db_manager.update_category(self.selected_id, update_data)
            self.clear_entries()
            self.set_editing_mode(False)
            self.load_categories()
            # Notificar al frame de productos
            if self.products_frame:
                self.products_frame.refresh_categories()

    def remove_category(self):
        selected_item = self.tree.focus()
        if selected_item:
            category_id = self.tree.item(selected_item, 'values')[0]
            self.db_manager.delete_category(category_id)
            self.load_categories()
            # Notificar al frame de productos
            if self.products_frame:
                self.products_frame.refresh_categories()