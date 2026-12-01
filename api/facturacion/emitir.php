<?php
require_once __DIR__ . '/../db.php';

/* -------------------------------------------------------------------------
 * Helpers de stock. Las cantidades se leen/suman de productoxubicaciones.
 * ---------------------------------------------------------------------- */

function emitir_decimal_sql(float $valor): string
{
    return number_format($valor, 2, '.', '');
}

function emitir_fallar($com, string $mensaje, int $codigo = 400): void
{
    mysqli_rollback($com);
    error_api($mensaje, $codigo);
}

function emitir_bloquear($com, array $ids_producto): void
{
    $ids = [];
    foreach ($ids_producto as $id_producto) {
        $id_producto = (int) $id_producto;
        if ($id_producto > 0) {
            $ids[$id_producto] = true;
        }
    }
    $ids = array_keys($ids);
    sort($ids, SORT_NUMERIC);

    foreach ($ids as $id_producto) {
        mysqli_query(
            $com,
            "SELECT id FROM productoxubicaciones
             WHERE id_producto = $id_producto ORDER BY id ASC FOR UPDATE"
        );
    }
}

function emitir_stock($com, int $id_producto): int
{
    $resultado = mysqli_query(
        $com,
        "SELECT COALESCE(SUM(cantidad), 0) AS stock
         FROM productoxubicaciones WHERE id_producto = $id_producto"
    );
    $fila = mysqli_fetch_assoc($resultado);
    return (int) ($fila['stock'] ?? 0);
}

function emitir_descontar($com, int $id_producto, int $cantidad): void
{
    if ($cantidad <= 0) {
        return;
    }
    $restante = $cantidad;
    $resultado = mysqli_query(
        $com,
        "SELECT id, cantidad FROM productoxubicaciones
         WHERE id_producto = $id_producto AND cantidad > 0 ORDER BY id ASC"
    );
    while ($fila = mysqli_fetch_assoc($resultado)) {
        if ($restante <= 0) {
            break;
        }
        $id_pxu = (int) $fila['id'];
        $disp = (int) $fila['cantidad'];
        $usar = min($disp, $restante);
        mysqli_query($com, "UPDATE productoxubicaciones SET cantidad = cantidad - $usar WHERE id = $id_pxu");
        $restante -= $usar;
    }
}

function emitir_reponer($com, int $id_producto, int $cantidad): void
{
    if ($cantidad <= 0) {
        return;
    }
    // Reponer en la primera ubicación disponible
    $resultado = mysqli_query(
        $com,
        "SELECT id FROM productoxubicaciones WHERE id_producto = $id_producto ORDER BY id ASC LIMIT 1"
    );
    $fila = mysqli_fetch_assoc($resultado);
    if ($fila) {
        $id_pxu = (int) $fila['id'];
        mysqli_query($com, "UPDATE productoxubicaciones SET cantidad = cantidad + $cantidad WHERE id = $id_pxu");
    } else {
        mysqli_query($com, "INSERT INTO productoxubicaciones (id_producto, cantidad, habilitado) VALUES ($id_producto, $cantidad, 1)");
    }
}

$datos = datos_entrada();
$accion = texto($datos, 'accion') ?: 'crear';

mysqli_begin_transaction($com);

if ($accion === 'anular') {
    $id = entero($datos, 'id');
    if ($id === null || $id <= 0) {
        emitir_fallar($com, 'El id no es válido.', 400);
    }
    mysqli_query($com, "UPDATE facturas SET habilitado = 0 WHERE id = $id");
    mysqli_commit($com);
    exito('Factura anulada.', ['id' => $id]);
}

if ($accion === 'modificar') {
    $id = entero($datos, 'id');
    if ($id === null || $id <= 0) {
        emitir_fallar($com, 'El id no es válido.', 400);
    }
    // Reponer stock anterior
    $res = mysqli_query($com, "SELECT id_producto, cantidad FROM facturaxitems WHERE id_factura = $id AND habilitado = 1");
    while ($f = mysqli_fetch_assoc($res)) {
        emitir_reponer($com, (int) $f['id_producto'], (int) $f['cantidad']);
    }
    mysqli_query($com, "UPDATE facturaxitems SET habilitado = 0 WHERE id_factura = $id");
}

// Crear factura
$fecha = texto($datos, 'fecha') ?: date('Y-m-d');
$id_cliente = array_key_exists('id_cliente', $datos) ? (int) $datos['id_cliente'] : null;
$id_usuario = array_key_exists('id_usuario', $datos) ? (int) $datos['id_usuario'] : 1;
$total = 0;

$fecha_sql = "'" . escapar($com, $fecha) . "'";
$cliente_sql = $id_cliente ? $id_cliente : 'NULL';

mysqli_query(
    $com,
    "INSERT INTO facturas (fecha, id_usuario, id_cliente, total, habilitado) VALUES ($fecha_sql, $id_usuario, $cliente_sql, 0, 1)"
);
$id_factura = mysqli_insert_id($com);

$items = $datos['items'] ?? [];
if (!is_array($items)) {
    $items = [];
}

$ids_producto = [];
foreach ($items as $item) {
    $ids_producto[] = (int) ($item['id_producto'] ?? 0);
}
emitir_bloquear($com, $ids_producto);

foreach ($items as $item) {
    $id_producto = (int) ($item['id_producto'] ?? 0);
    $cantidad = (int) ($item['cantidad'] ?? 0);
    if ($id_producto <= 0 || $cantidad <= 0) {
        continue;
    }
    // Precio del producto
    $res = mysqli_query($com, "SELECT precio FROM productos WHERE id = $id_producto LIMIT 1");
    $prod = mysqli_fetch_assoc($res);
    $precio = (float) ($prod['precio'] ?? 0);

    $stock = emitir_stock($com, $id_producto);
    if ($stock < $cantidad) {
        emitir_fallar($com, "Stock insuficiente para el producto $id_producto.", 400);
    }
    emitir_descontar($com, $id_producto, $cantidad);

    $precio_sql = emitir_decimal_sql($precio);
    mysqli_query(
        $com,
        "INSERT INTO facturaxitems (id_factura, id_producto, cantidad, precio, habilitado) VALUES ($id_factura, $id_producto, $cantidad, $precio_sql, 1)"
    );
    $total += $precio * $cantidad;
}

// Actualizar total
$total_sql = emitir_decimal_sql($total);
mysqli_query($com, "UPDATE facturas SET total = $total_sql WHERE id = $id_factura");

// Registrar venta
foreach ($items as $item) {
    $id_producto = (int) ($item['id_producto'] ?? 0);
    $cantidad = (int) ($item['cantidad'] ?? 0);
    if ($id_producto <= 0 || $cantidad <= 0) {
        continue;
    }
    $res = mysqli_query($com, "SELECT precio FROM productos WHERE id = $id_producto LIMIT 1");
    $prod = mysqli_fetch_assoc($res);
    $precio = (float) ($prod['precio'] ?? 0);
    $precio_sql = emitir_decimal_sql($precio);
    $fecha_sql = "'" . escapar($com, $fecha) . "'";
    mysqli_query(
        $com,
        "INSERT INTO ventas (id_factura, id_producto, cantidad, precio, fecha, habilitado) VALUES ($id_factura, $id_producto, $cantidad, $precio_sql, $fecha_sql, 1)"
    );
}

mysqli_commit($com);
exito('Factura emitida.', ['id' => $id_factura]);
