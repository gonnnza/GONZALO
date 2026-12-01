<?php
// Prueba de integración aislada para api/facturacion/emitir.php.
// Crea una base temporal, siembra datos mínimos y ejecuta el endpoint real en
// procesos hijos. No toca la base `sistema_facturacion`. Borra la base al final.
//
// Requiere PHP con mysqli + MySQL. Uso:
//   php tests/verificar_emitir.php
//   (opcional) DB_HOST DB_PORT DB_USER DB_PASSWORD por entorno.

mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);

const API_SECRET_TEST = 'facturacion-secret-local-cambiar-en-produccion';

$host = getenv('DB_HOST') ?: 'localhost';
$port = (int) (getenv('DB_PORT') ?: 3306);
$user = getenv('DB_USER') ?: 'root';
$pw = getenv('DB_PASSWORD') ?: '';
$archivo = dirname(__DIR__) . '/api/facturacion/emitir.php';

$db = new mysqli($host, $user, $pw, '', $port);
$nombre = 'gonzalo_test_' . bin2hex(random_bytes(6));
$creada = false;

function comprobar($condicion, $mensaje)
{
    if (!$condicion) {
        throw new RuntimeException($mensaje);
    }
}

function base64url($datos)
{
    return rtrim(strtr(base64_encode($datos), '+/', '-_'), '=');
}

function token_prueba(): string
{
    $json = json_encode([
        'uid' => 1,
        'roles' => ['Administrador'],
        'rol' => 'admin',
        'iat' => time(),
        'exp' => time() + 3600,
    ], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    $firma = hash_hmac('sha256', $json, API_SECRET_TEST);
    return base64url($json) . '.' . base64url($firma);
}

function peticion(array $datos): array
{
    global $nombre, $archivo, $host, $port, $user, $pw;
    $token = token_prueba();
    $codigo =
        'putenv("DB_NAME=".' . var_export($nombre, true) . ');'
        . 'putenv("DB_HOST=".' . var_export($host, true) . ');'
        . 'putenv("DB_PORT=".' . var_export((string) $port, true) . ');'
        . 'putenv("DB_USER=".' . var_export($user, true) . ');'
        . 'putenv("DB_PASSWORD=".' . var_export($pw, true) . ');'
        . 'putenv("API_SECRET=".' . var_export(API_SECRET_TEST, true) . ');'
        . '$_SERVER["REQUEST_METHOD"]="POST";'
        . '$_SERVER["SCRIPT_NAME"]="/api/facturacion/emitir.php";'
        . '$_SERVER["REQUEST_URI"]="/api/facturacion/emitir.php";'
        . '$_SERVER["HTTP_AUTHORIZATION"]=' . var_export('Bearer ' . $token, true) . ';'
        . '$_SERVER["HTTP_X_AUTH_TOKEN"]=' . var_export($token, true) . ';'
        . '$_GET=[];$_POST=' . var_export($datos, true) . ';'
        . 'require ' . var_export($archivo, true) . ';';
    $proceso = proc_open([PHP_BINARY, '-r', $codigo], [1 => ['pipe', 'w'], 2 => ['pipe', 'w']], $pipes);
    $salida = stream_get_contents($pipes[1]);
    $error = stream_get_contents($pipes[2]);
    fclose($pipes[1]);
    fclose($pipes[2]);
    proc_close($proceso);
    comprobar($error === '', 'stderr: ' . $error . ' | stdout: ' . $salida);
    return json_decode($salida, true, 512, JSON_THROW_ON_ERROR);
}

function stock($id_producto)
{
    global $db, $nombre;
    return (int) $db->query(
        "SELECT COALESCE(SUM(cantidad),0) FROM `$nombre`.producto_cantidad WHERE id_producto=" . (int) $id_producto
    )->fetch_row()[0];
}

try {
    $db->query("CREATE DATABASE `$nombre` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci");
    $creada = true;
    $db->query("USE `$nombre`");

    // Esquema mínimo compatible con emitir.php.
    $db->query('CREATE TABLE usuario (id INT AUTO_INCREMENT PRIMARY KEY, nombre VARCHAR(100), apellido VARCHAR(100), dni VARCHAR(20), telefono VARCHAR(30), email VARCHAR(150), direccion VARCHAR(255), habilitado TINYINT(1) NOT NULL DEFAULT 1, contrasenia VARCHAR(255)) ENGINE=InnoDB');
    $db->query('CREATE TABLE rol (id INT AUTO_INCREMENT PRIMARY KEY, nombre VARCHAR(100), habilitado TINYINT(1) NOT NULL DEFAULT 1) ENGINE=InnoDB');
    $db->query('CREATE TABLE estado (id INT AUTO_INCREMENT PRIMARY KEY, estado VARCHAR(100), habilitado TINYINT(1) NOT NULL DEFAULT 1) ENGINE=InnoDB');
    $db->query('CREATE TABLE cliente (id INT AUTO_INCREMENT PRIMARY KEY, nombre VARCHAR(100), apellido VARCHAR(100), dni VARCHAR(20), habilitado TINYINT(1) NOT NULL DEFAULT 1) ENGINE=InnoDB');
    $db->query('CREATE TABLE producto (id INT AUTO_INCREMENT PRIMARY KEY, nombre VARCHAR(150), id_proveedor INT, precio DECIMAL(12,2) NOT NULL DEFAULT 0, categoria VARCHAR(100), habilitado TINYINT(1) NOT NULL DEFAULT 1) ENGINE=InnoDB');
    $db->query('CREATE TABLE producto_cantidad (id INT AUTO_INCREMENT PRIMARY KEY, id_producto INT NOT NULL, id_estado INT NOT NULL, cantidad INT NOT NULL DEFAULT 0, habilitado TINYINT(1) NOT NULL DEFAULT 1) ENGINE=InnoDB');
    $db->query('CREATE TABLE facturacion (id INT AUTO_INCREMENT PRIMARY KEY, fecha DATE NOT NULL, id_usuario INT, id_estado INT, id_cliente INT, id_vendedor INT, numero VARCHAR(30), descuento DECIMAL(5,2) NOT NULL DEFAULT 0, subtotal DECIMAL(12,2) NOT NULL DEFAULT 0, total DECIMAL(12,2) NOT NULL DEFAULT 0, observacion VARCHAR(255), habilitado TINYINT(1) NOT NULL DEFAULT 1) ENGINE=InnoDB');
    $db->query('CREATE TABLE detalle_facturacion (id INT AUTO_INCREMENT PRIMARY KEY, id_facturacion INT NOT NULL, id_producto INT NOT NULL, cantidad INT NOT NULL, precio_unitario DECIMAL(12,2) NOT NULL, descuento DECIMAL(5,2) NOT NULL DEFAULT 0, subtotal DECIMAL(12,2) NOT NULL DEFAULT 0) ENGINE=InnoDB');
    $db->query('CREATE TABLE ventas (id INT AUTO_INCREMENT PRIMARY KEY, id_factura INT NOT NULL, id_cliente INT, id_vendedor INT, id_producto INT NOT NULL, cantidad INT NOT NULL, precio DECIMAL(12,2) NOT NULL, total DECIMAL(12,2) NOT NULL, fecha DATE NOT NULL, habilitado TINYINT(1) NOT NULL DEFAULT 1, UNIQUE KEY uq_ventas_factura (id_factura, id_producto)) ENGINE=InnoDB');
    $db->query('CREATE TABLE historial_acciones (id INT AUTO_INCREMENT PRIMARY KEY, id_usuario INT, accion VARCHAR(30) NOT NULL, entidad VARCHAR(60) NOT NULL, id_registro INT, detalle VARCHAR(255), fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB');

    // Seeds mínimos.
    $db->query("INSERT INTO rol(id,nombre) VALUES(1,'Administrador')");
    $db->query("INSERT INTO estado(id,estado) VALUES(1,'Disponible')");
    $db->query("INSERT INTO usuario(id,nombre,apellido,dni,habilitado) VALUES(1,'Vendedor','Prueba','1',1)");
    $db->query("INSERT INTO cliente(id,nombre,apellido,dni,habilitado) VALUES(1,'Cliente','Prueba','2',1)");
    $db->query("INSERT INTO producto(id,nombre,precio,habilitado) VALUES(1,'Producto prueba',10,1),(2,'Otro producto',20,1)");
    $db->query("INSERT INTO producto_cantidad(id_producto,id_estado,cantidad) VALUES(1,1,5),(2,1,4)");

    $base = [
        'accion' => 'crear',
        'fecha' => '2026-11-30',
        'id_cliente' => 1,
        'id_vendedor' => 1,
        'descuento' => 0,
        'observacion' => 'Prueba',
        'items' => [['id_producto' => 1, 'cantidad' => 2, 'descuento' => 10]],
    ];

    // 1) Alta: precio en servidor, descuento, stock descontado.
    $r = peticion($base);
    comprobar(isset($r['id']) && $r['ok'], json_encode($r));
    $id = $r['id'];
    comprobar(abs($r['total'] - 18.0) < 0.001, 'Total incorrecto: ' . json_encode($r));
    comprobar(stock(1) === 3, 'Crear no descontó stock.');
    $db->query("SELECT COUNT(*) FROM `$nombre`.detalle_facturacion")->fetch_row();

    // 2) Modificación: reintegra y vuelve a descontar sin duplicar.
    $mod = $base;
    $mod['accion'] = 'modificar';
    $mod['id'] = $id;
    $r = peticion($mod);
    comprobar(isset($r['id']), 'Modificar falló. ' . json_encode($r));
    comprobar(stock(1) === 3, 'Modificar duplicó el descuento de stock.');

    // 3) Stock insuficiente: error y rollback (no altera stock).
    $malo = $mod;
    $malo['items'] = [['id_producto' => 1, 'cantidad' => 99, 'descuento' => 0]];
    $r = peticion($malo);
    comprobar(isset($r['error']) || (isset($r['ok']) && !$r['ok']), 'Aceptó stock insuficiente.');
    comprobar(stock(1) === 3, 'Error alteró el stock.');

    // 4) Anulación: deshabilita sin reponer stock.
    $r = peticion(['accion' => 'anular', 'id' => $id]);
    comprobar(isset($r['id']), 'Anulación falló. ' . json_encode($r));
    comprobar(stock(1) === 3, 'Anulación repuso stock.');
    $habilitada = (int) $db->query(
        "SELECT habilitado FROM `$nombre`.facturacion WHERE id=" . (int) $id
    )->fetch_row()[0];
    comprobar($habilitada === 0, 'Anulación no deshabilitó la factura.');

    // 5) No se puede modificar una factura anulada.
    $r = peticion($mod);
    comprobar(isset($r['error']) || (isset($r['ok']) && !$r['ok']), 'Modificó una factura anulada.');

    echo "OK: alta, total, modificación, rollback de stock, anulación y protección; base temporal eliminada.\n";
} finally {
    if ($creada) {
        $db->query("DROP DATABASE `$nombre`");
    }
}
