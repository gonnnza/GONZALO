# Sistema de Facturación

Aplicación de escritorio en Python/Tkinter con una API REST en PHP y
MySQL/MariaDB. Administra clientes, usuarios, roles, estados, proveedores,
productos, stock, facturación, ventas, historial y configuración del negocio.

La aplicación está separada en cuatro partes:

- `views/` → interfaz Tkinter.
- `controllers/` → puente entre las vistas y la API.
- `apis_call/` → clientes HTTP de la API (envían el token de sesión).
- `api/` → endpoints PHP que acceden a MySQL.

## Requisitos

- XAMPP con Apache y MySQL/MariaDB iniciados.
- Python 3.10 o superior.
- Extensión `mysqli` de PHP habilitada (XAMPP la trae activa).

## Puesta en marcha en XAMPP

1. Copiar la carpeta `api/` dentro de `C:\xampp\htdocs\api`
   (debe quedar `C:\xampp\htdocs\api\usuario\listar.php`, etc.).
2. Abrir el panel de XAMPP e iniciar **Apache** y **MySQL**.
3. Crear el entorno e instalar dependencias:

   ```powershell
   cd "C:\ruta\al\proyecto"
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. Crear la base de datos y el usuario inicial:

   ```powershell
   python init_db.py
   ```

   El script es idempotente: se puede ejecutar varias veces, no borra datos
   y agrega las columnas nuevas a bases creadas por versiones anteriores.

5. Abrir la aplicación:

   ```powershell
   python app.py
   ```

### Acceso inicial

| Campo | Valor |
|---|---|
| Correo | `admin@facturacion.com` |
| Contraseña | `admin123` |

Cambiá la contraseña desde **Empleados** después del primer ingreso.
También podés crear tu propia cuenta desde **Crear cuenta** en el login
(el primer usuario del sistema queda como Administrador).

## Configuración

### Python

Los valores por defecto están en `config.py` y se pueden sobreescribir con
variables de entorno:

| Variable | Valor por defecto |
|---|---|
| `DB_HOST` | `localhost` |
| `DB_PORT` | `3306` |
| `DB_USER` | `root` |
| `DB_PASSWORD` | *(vacío, valor de XAMPP)* |
| `DB_NAME` | `sistema_facturacion` |
| `DB_TIMEOUT` | `6` |
| `API_BASE_URL` | `http://localhost/api` |
| `API_TIMEOUT` | `10` |

### PHP

`api/db.php` usa las mismas variables (`DB_HOST`, `DB_PORT`, `DB_USER`,
`DB_PASSWORD`, `DB_NAME`). Para producción definí además:

| Variable | Uso |
|---|---|
| `API_SECRET` | Clave con la que se firman los tokens. **Cambiarla** fuera de local. |

El token de sesión se genera al iniciar sesión, se guarda en el cliente Python
y se envía automáticamente en las cabeceras `Authorization` y `X-Auth-Token`.
Vence a las 8 horas.

## Roles y permisos

El menú se adapta al rol y la API valida los permisos en cada endpoint:

| Módulo | Administrador | Gerente | Empleado |
|---|---|---|---|
| Clientes | ✔ | ✔ | ✔ |
| Facturación y Ventas | ✔ | ✔ | ✔ |
| Proveedores, Productos, Stock, Estados | ✔ | ✔ | solo consulta |
| Empleados, Roles, Permisos | ✔ | ✘ | ✘ |
| Historial y Configuración | ✔ | ✘ | ✘ |

Los roles se asignan desde **Permisos**. Se reconocen `Administrador`,
`Gerente`/`Supervisor` y `Empleado`/`Vendedor`.

## Funcionalidades

- Login con validación local, usuario habilitado y roles.
- Registro self-service y recuperación de contraseña por correo + DNI.
- Contraseñas guardadas con PBKDF2-SHA256 + sal (Python y PHP usan el mismo
  formato).
- Menú principal con permisos por rol y tarjeta de usuario.
- CRUD de clientes, usuarios, roles, estados, proveedores, productos y stock,
  con búsqueda sin distinguir mayúsculas ni acentos, **paginación**,
  validaciones por tipo de dato y atajos de teclado.
- **Facturación completa**: cliente, vendedor, ítems, precios calculados en el
  servidor, descuentos por ítem y por factura, stock descontado en una
  transacción con bloqueos, modificación con reintegro y anulación.
- **Analizador de ventas**: indicadores, ranking, gráficos, filtros y
  exportación CSV.
- **Historial de acciones** paginado y buscable, y **configuración del negocio**.
- Baja lógica (`habilitado`) en lugar de borrado físico.

### Atajos de las vistas CRUD

| Atajo | Acción |
|---|---|
| `Ctrl+S` | Guardar |
| `Ctrl+F` | Ir al buscador |
| `Esc` | Limpiar formulario y selección |
| `Enter` | Guardar desde un campo |

## Endpoints de la API

Cada recurso tiene cuatro archivos dentro de `api/<recurso>/`:

| Archivo | Método | Acción |
|---|---|---|
| `listar.php` | `GET` | Lista registros. Acepta `?id=` |
| `crear.php` | `POST` | Crea un registro (JSON) |
| `actualizar.php` | `PUT` | Actualiza un registro (JSON con `id`) |
| `eliminar.php` | `DELETE` | Da de baja un registro (`?id=`) |

Recursos y endpoints especiales:

```
api/auth/login.php        POST  → usuario, roles, rol y token
api/auth/registro.php     POST  → registro público
api/auth/recuperar.php    POST  → nueva contraseña por correo + DNI
api/usuario/              api/usuario_rol/     api/rol/
api/estados/              api/proveedor/       api/producto/
api/producto_cantidad/    api/facturacion/     api/detalle_facturacion/
api/cliente/
api/facturacion/emitir.php  POST → crear | modificar | anular
api/historial.php           GET  → paginado y buscable
api/ventas.php              GET  → dataset del analizador
api/configuracion.php       GET / POST
```

### Contrato de `emitir.php`

```json
{
  "accion": "crear",
  "fecha": "2026-11-30",
  "id_cliente": 3,
  "id_vendedor": 1,
  "descuento": 10,
  "observacion": "Entrega en sucursal",
  "items": [
    { "id_producto": 5, "cantidad": 2, "descuento": 0 }
  ]
}
```

Para `modificar` se agrega `"id"`; para `anular` sólo se necesitan
`"accion": "anular"` e `"id"`. El servidor toma los precios de la tabla
`producto`, calcula subtotales y total, controla stock y alimenta `ventas`.

## Estructura

```
app.py                 Flujo login → panel → logout → login
config.py              Configuración de MySQL
init_db.py             Creación del esquema, migraciones y datos iniciales
seguridad.py           Hash y verificación de contraseñas en Python
errors.py              Errores de dominio
utils.py               Helpers compartidos
models/                Entidades (dataclasses)
controllers/           Puente entre vistas y API
apis_call/             Clientes HTTP de la API
views/                 Interfaz Tkinter
views/theme.py         Paleta, estilos y helpers visuales
api/                   Backend PHP (autenticación, permisos y CRUD)
bdd                    Script SQL de ejemplo (destructivo)
tests/                 Pruebas unitarias
```

## Notas sobre la base de datos

El esquema canónico es el de `init_db.py`. Además de las tablas originales
(`usuario`, `usuario_rol`, `rol`, `estado`, `proveedor`, `producto`,
`producto_cantidad`, `facturacion`, `detalle_facturacion`) se agregan
`cliente`, `ventas`, `historial_acciones`, `configuracion_negocio`,
`permiso` y `rol_permiso`.

`init_db.py` usa `information_schema` para agregar columnas nuevas sin borrar
datos. El archivo `bdd` contiene un script de demostración que **borra y
recrea** la base (`DROP DATABASE`). Después de importarlo podés ejecutar
`init_db.py` para asegurar el usuario administrador y las columnas nuevas.

## Pruebas

```powershell
python -m unittest discover -s tests
```

## Variables de entorno adicionales

Además de las de conexión, `API_SECRET` firma los tokens (definila en Apache
en producción) y `API_BASE_URL`/`API_TIMEOUT` controlan el cliente Python.

## Temas y accesibilidad

- **Selector de tema claro/oscuro** persistente en el menú principal; la
  preferencia se guarda en `~/.sistema_facturacion_tema.json`.
- **Atajos de teclado** consistentes (`Ctrl+S`, `Ctrl+F`, `Ctrl+L`, `F5`,
  `Esc`) tanto en las grillas CRUD como en las vistas nuevas.
- **Filtros** por texto, fecha (`Desde`/`Hasta`) y estado (`Sí`/`No`) en las
  grillas, además de paginación.
- **Sesión:** si la API responde `401`, la aplicación limpia el token, avisa y
  vuelve al login automáticamente.

## Permisos granulares

Además de los roles, las tablas `permiso` y `rol_permiso` guardan claves como
`clientes.escribir` o `historial.ver`. `autorizar_endpoint()` valida contra
la base de datos cuando el rol tiene permisos sembrados y, si no, usa la
matriz embebida. `python init_db.py` siembra el catálogo y la asignación
inicial.

## Operación multiplataforma

Scripts listos para Linux/macOS y Windows (en la raíz del proyecto):

| Acción | Linux / macOS | Windows (cmd) | Windows (PowerShell) |
|---|---|---|---|
| Instalar dependencias | `./setup.sh` | `setup.bat` | `python -m venv .venv && .venv\\Scripts\\pip install -r requirements.txt` |
| Preparar TODO (venv+deps+.env+BD) | `./preparar_todo.sh` | `preparar_todo.bat` | `python scripts/preparar_todo.py` |
| Ejecutar la app | `./run.sh` | `run.bat` | `./run.ps1` |
| Preparar base + app | `./iniciar.sh` | `iniciar.bat` | `python scripts/iniciar.py` |
| Correr tests | `./tests.sh` | `tests.bat` | `python -m unittest discover -s tests -v` |

- **Arranque manual:** `python scripts/iniciar.py` (ejecuta `init_db.py` y abre la
  app; requiere Apache + MySQL ya iniciados y la API en `API_BASE_URL`).
- **Backups:** `python scripts/backup_db.py [conservar] [dir]` genera
  `backups/<db>_YYYYMMDD_HHMMSS.sql` con `mysqldump` y rota los viejos.
- **CI:** `.github/workflows/ci.yml` corre los tests Python y la prueba de
  integración PHP en una base temporal.

## Pruebas

```powershell
python -m unittest discover -s tests
```

PHP (requiere MySQL + php): `php tests/verificar_emitir.php`
