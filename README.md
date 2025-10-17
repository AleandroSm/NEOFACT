# NEOFACT (Tkinter + MongoDB)

Aplicación de escritorio (Tkinter) para administrar catálogo, variantes, clientes, pedidos y facturas sobre MongoDB.

## Requisitos
- Python 3.10+
- MongoDB en tu máquina o accesible por red
- Pip

## Instalación
1. (Opcional) Crea y activa un entorno virtual:
   - PowerShell (Windows):
```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
2. Instala dependencias:
```bash
pip install pymongo bson
```
Nota: `bson` viene con `pymongo`, pero algunos entornos requieren instalarlo explícitamente.

## Configuración de la Base de Datos
- La conexión se define en `app.py` dentro de `MongoManager`:
```python
self.client = MongoClient('mongodb://localhost:27017/')
self.db = self.client['Facturacion_Catalogos']
```
- Cambia la URL/nombre de BD si usas otro servidor o base.

## Ejecutar la App
Desde la carpeta del proyecto:
```bash
python app.py
```
