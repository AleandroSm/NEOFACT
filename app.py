import tkinter as tk
from tkinter import ttk
from pymongo import MongoClient
from bson.objectid import ObjectId

from product import ProductCrudFrame
from category import CategoryCrudFrame
from client import CustomerCrudFrame
from order import OrderCrudFrame
from invoice import InvoiceCrudFrame

# --- 1. CLASE PARA GESTIONAR LA BASE DE DATOS ---
class MongoManager:
    def __init__(self, db_name='Facturacion_Catalogos'):
        # CONEXIÓN FICTICIA (¡Reemplaza con tu URL real!)
        self.client = MongoClient('mongodb://localhost:27017/') 
        self.db = self.client[db_name]

    # --- Métodos para PRODUCTOS ---
    def get_all_products(self):
        return list(self.db.productos.find({}))

    def get_product_by_id(self, product_id):
        """Recupera un producto específico por su ID."""
        from bson.objectid import ObjectId
        return self.db.productos.find_one({'_id': ObjectId(product_id)})

    def create_product(self, data):
        # Aquí puedes convertir strings a números o validar datos
        #data['precio_base'] = float(data['precio_base'])
        return self.db.productos.insert_one(data)

    def delete_product(self, product_id):
        # Se asegura de convertir la cadena de ID a ObjectId
        return self.db.productos.delete_one({'_id': ObjectId(product_id)})

    def update_product(self, product_id, data):
        # Los productos base ya no requieren precio_base ni stock
        # Estos se manejan a nivel de variantes
        return self.db.productos.update_one(
            {'_id': ObjectId(product_id)},
            {'$set': data}
        )
    def get_all_categories(self):
        return list(self.db.categorias.find({}))

    def create_category(self, data):
        return self.db.categorias.insert_one(data)

    def delete_category(self, category_id):
        # Eliminar una categoría por ID
        return self.db.categorias.delete_one({'_id': ObjectId(category_id)})

    def update_category(self, category_id, data):
        # Actualiza una categoría por ID. No requiere conversiones de tipo aquí.
        return self.db.categorias.update_one(
            {'_id': ObjectId(category_id)},
            {'$set': data}
        )
    

    # --- Métodos para CLIENTES ---

    def get_customer(self, customer_id):
        """Recupera un cliente específico por su ID."""
        from bson.objectid import ObjectId
        return self.db.clientes.find_one({'_id': ObjectId(customer_id)})

    def get_all_customers(self):
        """Recupera todos los documentos de la colección 'clientes'."""
        return list(self.db.clientes.find({}))

    def create_customer(self, data):
        """Inserta un nuevo cliente. La fecha de registro se añade aquí."""
        import datetime
        data['fecha_registro'] = datetime.datetime.now()
        # Inicializa 'direcciones' como un array vacío si no se proporciona (la GUI lo gestionará)
        if 'direcciones' not in data:
            data['direcciones'] = []
            
        return self.db.clientes.insert_one(data)

    def update_customer(self, customer_id, data):
        """Actualiza la información básica del cliente."""
        # Se excluye la actualización de la lista de direcciones completa desde la función base.
        # Las direcciones se actualizarán por un método específico.
        update_fields = {k: v for k, v in data.items() if k not in ['direcciones']}
        
        return self.db.clientes.update_one(
            {'_id': ObjectId(customer_id)},
            {'$set': update_fields}
        )

    def delete_customer(self, customer_id):
        """Elimina un cliente por su ID."""
        return self.db.clientes.delete_one({'_id': ObjectId(customer_id)})

    # ... otros métodos ...
    
    # --- Métodos para SUBDOCUMENTOS (Direcciones) ---

    def get_customer_fiscal_data(self, customer_id):
        """Recupera el array de datos fiscales de un cliente específico."""
        from bson.objectid import ObjectId
        customer = self.db.clientes.find_one(
            {'_id': ObjectId(customer_id)},
            {'datos_fiscales': 1}  # Proyección para obtener solo el campo 'datos_fiscales'
        )
        return customer.get('datos_fiscales', []) if customer else []

    def add_customer_fiscal_data(self, customer_id, fiscal_data):
        """Añade nuevos datos fiscales al array 'datos_fiscales'."""
        from bson.objectid import ObjectId
        
        # Validar RFC
        if not fiscal_data.get('rfc'):
            raise ValueError("El RFC es obligatorio")
            
        result = self.db.clientes.update_one(
            {'_id': ObjectId(customer_id)},
            {'$push': {'datos_fiscales': fiscal_data}}
        )
        return result

    def remove_customer_fiscal_data(self, customer_id, fiscal_data_index):
        """
        Elimina datos fiscales por su índice en el array.
        """
        from bson.objectid import ObjectId
        
        # 1. Anular el elemento en la posición específica
        self.db.clientes.update_one(
            {'_id': ObjectId(customer_id)},
            {'$unset': {f'datos_fiscales.{fiscal_data_index}': 1}}
        )

        # 2. Eliminar los elementos anulados
        result = self.db.clientes.update_one(
            {'_id': ObjectId(customer_id)},
            {'$pull': {'datos_fiscales': None}}
        )
        return result

    def update_customer_fiscal_data(self, customer_id, fiscal_data_index, fiscal_data):
        """Actualiza los datos fiscales existentes."""
        from bson.objectid import ObjectId
        
        # Validar RFC
        if not fiscal_data.get('rfc'):
            raise ValueError("El RFC es obligatorio")
            
        result = self.db.clientes.update_one(
            {'_id': ObjectId(customer_id)},
            {'$set': {f'datos_fiscales.{fiscal_data_index}': fiscal_data}}
        )
        return result
    
    # ... otros métodos para clientes, productos y categorías ...

    # --- Métodos para CARACTERÍSTICAS/ATRIBUTOS ---
    
    def get_all_attributes(self):
        """Recupera todas las características/atributos disponibles."""
        return list(self.db.atributos.find({}))

    def create_attribute(self, data):
        print('DEBUG APP.PY insert_one recibe:', data)  # Diagnóstico definitivo
        return self.db.atributos.insert_one(data)
    
    def update_attribute(self, attribute_id, data):
        """Actualiza una característica existente."""
        from bson.objectid import ObjectId
        return self.db.atributos.update_one(
            {'_id': ObjectId(attribute_id)},
            {'$set': data}
        )
    
    def delete_attribute(self, attribute_id):
        """Elimina una característica por su ID."""
        from bson.objectid import ObjectId
        return self.db.atributos.delete_one({'_id': ObjectId(attribute_id)})

    # --- Métodos para VARIANTES DE PRODUCTOS ---
    
    def get_product_variants(self, product_id):
        """Recupera todas las variantes de un producto específico."""
        from bson.objectid import ObjectId
        return list(self.db.variantes.find({'producto_id': ObjectId(product_id)}))
    
    def create_product_variant(self, data):
        """Crea una nueva variante de producto."""
        from bson.objectid import ObjectId
        data['producto_id'] = ObjectId(data['producto_id'])
        data['precio'] = float(data['precio'])
        data['stock'] = int(data['stock'])
        
        # Verificar que el SKU no exista
        if self.db.variantes.find_one({'sku': data['sku']}):
            raise ValueError(f"El SKU '{data['sku']}' ya existe en otra variante")
        
        return self.db.variantes.insert_one(data)
    
    def update_product_variant(self, variant_id, data):
        """Actualiza una variante existente."""
        from bson.objectid import ObjectId
        if 'precio' in data:
            data['precio'] = float(data['precio'])
        if 'stock' in data:
            data['stock'] = int(data['stock'])
        
        # Verificar que el SKU no exista en otra variante
        if 'sku' in data:
            existing = self.db.variantes.find_one({
                'sku': data['sku'],
                '_id': {'$ne': ObjectId(variant_id)}
            })
            if existing:
                raise ValueError(f"El SKU '{data['sku']}' ya existe en otra variante")
        
        return self.db.variantes.update_one(
            {'_id': ObjectId(variant_id)},
            {'$set': data}
        )
    
    def delete_product_variant(self, variant_id):
        """Elimina una variante por su ID."""
        from bson.objectid import ObjectId
        return self.db.variantes.delete_one({'_id': ObjectId(variant_id)})
    
    def get_variant_by_characteristics(self, product_id, characteristics):
        """Busca una variante específica por sus características."""
        from bson.objectid import ObjectId
        query = {'producto_id': ObjectId(product_id)}
        query.update(characteristics)
        return self.db.variantes.find_one(query)

    # --- Métodos para PEDIDOS ---

    def get_order(self, order_id):
        """Recupera un pedido específico por su ID."""
        from bson.objectid import ObjectId
        return self.db.pedidos.find_one({'_id': ObjectId(order_id)})

    def get_all_orders(self):
        """Recupera todos los documentos de la colección 'pedidos'."""
        return list(self.db.pedidos.find({}).sort("fecha_pedido", -1)) # Ordenar por fecha descendente

    def get_available_products_for_order(self):
        """Recupera ID, SKU y nombre de los productos para la selección de ítems."""
        productos = list(self.db.productos.find(
           
        ))
        
        return productos

    def create_order(self, data):
        """
        Inserta un nuevo pedido. 
        Requiere data['items'] con los detalles de la compra.
        """
        import datetime
        from bson.objectid import ObjectId
        
        data['fecha_pedido'] = datetime.datetime.now()
        data['cliente_id'] = ObjectId(data['cliente_id']) # Convertir el string del cliente a ObjectId
        
        # Calcular subtotal
        subtotal = sum(item['precio_unitario_compra'] * item['cantidad'] for item in data['items'])
        data['subtotal'] = round(subtotal, 2)
        
        # Calcular impuestos (16%)
        data['impuestos'] = round(subtotal * 0.16, 2)
        
        # Asegurar que costo_envio sea un float
        data['costo_envio'] = float(data.get('costo_envio', 0))
        
        # Calcular total final
        data['total_pagado'] = round(subtotal + data['impuestos'] + data['costo_envio'], 2)
        
        # Decrementar el stock
        for item in data['items']:
            # Decrementar el stock en la colección 'productos' (¡Transacción crítica!)
            self.db.productos.update_one(
                {'_id': ObjectId(item['producto_id']), 'stock': {'$gte': item['cantidad']}},
                {'$inc': {'stock': -item['cantidad']}}
            )
        
        # (2) Insertar el pedido
        return self.db.pedidos.insert_one(data)


    def delete_order(self, order_id):
        """
        Elimina un pedido y RESTAURA el stock de los productos.
        Esta es una operación crítica (compensación).
        """
        from bson.objectid import ObjectId
        order = self.db.pedidos.find_one({'_id': ObjectId(order_id)})
        
        if order and order['estado'] not in ['Cancelado', 'Entregado']:
            # Restaurar stock antes de eliminar el documento
            for item in order.get('items', []):
                self.db.productos.update_one(
                    {'_id': ObjectId(item['producto_id'])},
                    {'$inc': {'stock': item['cantidad']}}
                )
        
        return self.db.pedidos.delete_one({'_id': ObjectId(order_id)})

    # El update_order sería más complejo, normalmente solo se actualiza el 'estado'.
    def update_order_status(self, order_id, new_status):
        from bson.objectid import ObjectId
        return self.db.pedidos.update_one(
            {'_id': ObjectId(order_id)},
            {'$set': {'estado': new_status}}
        )
    
    # ... otros métodos para pedidos, clientes, productos y categorías ...

    # --- Métodos para FACTURAS ---

    def get_all_invoices(self):
        """Recupera todas las facturas."""
        return list(self.db.facturas.find({}).sort("fecha_emision", -1))

    def get_invoice_details(self, invoice_id):
        """Recupera los detalles completos de una factura específica."""
        from bson.objectid import ObjectId
        invoice = self.db.facturas.find_one({'_id': ObjectId(invoice_id)})
        if not invoice:
            return None
            
        # Enriquece los datos con información adicional si es necesario
        order = self.db.pedidos.find_one({'_id': invoice['pedido_id']})
        if order:
            invoice['order_status'] = order.get('estado', 'Desconocido')
            
        return invoice

    def update_invoice(self, invoice_id, invoice_data):
        """Actualiza una factura existente."""
        from bson.objectid import ObjectId
        
        # Asegurar que no se modifiquen campos críticos
        safe_data = {
            'items': invoice_data['items'],
            'total_facturado': invoice_data['total_facturado']
        }
        
        result = self.db.facturas.update_one(
            {'_id': ObjectId(invoice_id)},
            {'$set': safe_data}
        )
        
        if result.modified_count == 0:
            raise ValueError("No se encontró la factura o no se realizaron cambios")
        
        return result

    def delete_invoice(self, invoice_id):
        """Elimina una factura por su ID."""
        from bson.objectid import ObjectId
        return self.db.facturas.delete_one({'_id': ObjectId(invoice_id)})

    def generate_invoice_from_order(self, order_id_str):
        """
        Crea un documento de factura copiando datos inmutables del pedido y del cliente.
        """
        from bson.objectid import ObjectId
        import datetime

        order_id = ObjectId(order_id_str)

        # 1. Verificar si la factura ya existe para este pedido
        if self.db.facturas.find_one({'pedido_id': order_id}):
            raise ValueError("Ya existe una factura para este pedido.")

        # 2. Obtener los datos del Pedido y del Cliente (usando aggregation o find_one)
        order = self.db.pedidos.find_one({'_id': order_id})
        if not order:
            raise ValueError("Pedido no encontrado.")
        if order['estado'] not in ['Enviado', 'Entregado', 'Pagado']:
            raise ValueError("El pedido debe estar pagado y enviado para facturar.")

        client = self.db.clientes.find_one({'_id': order['cliente_id']})
        if not client:
            raise ValueError("Cliente no encontrado o eliminado.")

        # Buscar datos fiscales del cliente (asumimos la primera dirección de 'facturación')
        
        if not client['datos_fiscales'][0]['rfc']:
            raise ValueError("El cliente no tiene datos fiscales de facturación completos.")


        # 3. Preparar el documento de Factura (copiando y recalculando)
        
        # Simulación de cálculo de totales para la factura (debe coincidir con el pedido)
        monto_base = sum(item['precio_unitario_compra'] * item['cantidad'] for item in order['items'])
        
        # Documento final a insertar
        invoice_data = {
            'pedido_id': order_id,
            'cliente_id': order['cliente_id'],
            'numero_factura': f"F-{datetime.datetime.now().strftime('%Y%m%d%H%M')}", # Generar un número único
            'fecha_emision': datetime.datetime.now(),
            'datos_fiscales_cliente': {
                'nombre_receptor': client['nombre_completo'],
                'rfc_receptor': client['datos_fiscales'][0]['rfc'],
                'uso_cfdi': "G03 - Gastos en general" # Simplificado
            },
            'datos_fiscales_emisor': {'razon_social': 'NeoFact S.A. de C.V.', 'rfc': 'TTS991231ABC'}, # Fijo
            'monto_base': monto_base,
            'impuestos_detalles': [{'nombre': 'IVA (16%)', 'monto': order['impuestos']}],
            'total_facturado': order['total_pagado'],
            'estado_pago': 'Pagada',
            'items_facturados': order['items'] # Copia inmutable de los ítems del pedido
        }

        # 4. Insertar el documento de factura
        result = self.db.facturas.insert_one(invoice_data)

        # 5. Opcional: Actualizar el estado del pedido (ej. 'Facturado')
        self.db.pedidos.update_one({'_id': order_id}, {'$set': {'facturado': True}})
        
        return result


# --- 2. INICIO DE LA APLICACIÓN ---
if __name__ == '__main__':
    root = tk.Tk()
    root.title("NEOFACT")

    # Instanciar el gestor de la base de datos
    manager = MongoManager()

    notebook = ttk.Notebook(root)
    notebook.pack(pady=10, padx=10, expand=True, fill="both")
    
    # 2. Pestaña de Productos
    products_tab = ProductCrudFrame(notebook, manager)
    notebook.add(products_tab, text=' Productos ')
    
    # 3. Pestaña de Categorías
    categories_tab = CategoryCrudFrame(notebook, manager)
    notebook.add(categories_tab, text=' Categorías ')

    customers_tab = CustomerCrudFrame(notebook, manager) 
    notebook.add(customers_tab, text=' Clientes ')

    orders_tab = OrderCrudFrame(notebook, manager)
    notebook.add(orders_tab, text=' Pedidos ')

    invoices_tab = InvoiceCrudFrame(notebook, manager)
    notebook.add(invoices_tab, text=' Facturas ')

    
    # Conectar los frames
    categories_tab.set_products_frame(products_tab)
    products_tab.set_orders_frame(orders_tab)  # Conectar productos con pedidos
    orders_tab.set_invoices_frame(invoices_tab)  # <-- Añadido: conectar pedidos con facturas

    root.mainloop()