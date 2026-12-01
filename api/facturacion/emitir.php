<?php
require_once __DIR__ . '/../db.php';

/* -------------------------------------------------------------------------
 * Helpers de stock. Todas las cantidades se leen/suman de producto_cantidad
 * sin filtrar por estado: el estado es sólo un etiquetado del depósito.
 * Los bloqueos se toman antes de cualquier lectura de stock y en orden de
 * id_producto para evitar interbloqueos entre facturas concurrentes.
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
            "SELECT id FROM producto_cantidad
             WHERE id_producto = $id_producto ORDER BY id ASC FOR UPDATE"
        );
    }
}

function emitir_stock($com, int $id_producto): int
{
    $resultado = mysqli_query(
        $com,
        "SELECT COALESCE(SUM(cantidad), 0) AS stock
         FROM producto_cantidad WHERE id_producto = $id_producto"
    );
    $fila = mysqli_fetch_assoc($resultado);
    return (int) ($fila['stock'] ?? 0);
}

function emitir_descontar($com, int $id_producto, int $cantidad): void
{
    if ($cantidad <= 0) {
        return;
    }

    $resultado = mysqli_query(
        $com,
        "SELECT id, cantidad FROM producto_cantidad
         WHERE id_producto = $id_producto AND cantidad > 0
         ORDER BY id ASC"
    );
    $filas = [];
    while ($fila = mysqli_fetch_assoc($resultado)) {
        $filas[] = [
            'id' => (int) $fila['id'],
            'cantidad' => (int) $fila['cantidad'],
        ];
    }

    $restante = $cantidad;
    foreach ($filas as $fila) {
        if ($restante <= 0) {
            break;
        }
        $quitar = min($restante, $fila['cantidad']);
        mysqli_query(
            $com,
            "UPDATE producto_cantidad SET cantidad = cantidad - $quitar
             WHERE id = " . $fila['id']
        );
        $restante -= $quitar;
    }
}

function emitir_reintegrar($com, int $id_producto, int $cantidad): void
{
    if ($cantidad <= 0) {
        return;
    }

    $resultado = mysqli_query(
        $com,
        "SELECT id FROM producto_cantidad
         WHERE id_producto = $id_producto ORDER BY id ASC LIMIT 1"
    );
    $fila = mysqli_fetch_assoc($resultado);
    if ($fila !== null) {
        mysqli_query(
            $com,
            "UPDATE producto_cantidad SET cantidad = cantidad + $cantidad
             WHERE id = " . (int) $fila['id']
        );
        return;
    }

    // No hay ninguna fila de stock: la creamos con un estado habilitado.
    $estado = mysqli_fetch_assoc(mysqli_query(
        $com,
        'SELECT id FROM estado WHERE habilitado = 1 ORDER BY id ASC LIMIT 1'
    ));
    if ($estado === null) {
        return;
    }
    $id_estado = (int) $estado['id'];
    mysqli_query(
        $com,
        "INSERT INTO producto_cantidad (id_producto, id_estado, cantidad, habilitado)
         VALUES ($id_producto, $id_estado, $cantidad, 1)"
    );
}

function emitir_guardar_detalle(
    $com,
    int $id_factura,
    string $fecha_sql,
    int $id_cliente,
    int $id_vendedor,
    array $productos
): void {
    foreach ($productos as $producto) {
        $id_producto = (int) $producto['id'];
        $cantidad = (int) $producto['cantidad'];
        $precio_sql = emitir_decimal_sql((float) $producto['precio']);
        $descuento_sql = emitir_decimal_sql((float) $producto['descuento']);
        $subtotal_sql = emitir_decimal_sql((float) $producto['subtotal']);

        mysqli_query(
            $com,
            "INSERT INTO detalle_facturacion
                (id_facturacion, id_producto, cantidad, precio_unitario,
                 descuento, subtotal)
             VALUES ($id_factura, $id_producto, $cantidad, $precio_sql,
                $descuento_sql, $subtotal_sql)
             ON DUPLICATE KEY UPDATE
                cantidad = VALUES(cantidad),
                precio_unitario = VALUES(precio_unitario),
                descuento = VALUES(descuento),
                subtotal = VALUES(subtotal)"
        );

        mysqli_query(
            $com,
            "INSERT INTO ventas
                (id_factura, id_cliente, id_vendedor, id_producto, cantidad,
                 precio, total, fecha, habilitado)
             VALUES ($id_factura, $id_cliente, $id_vendedor, $id_producto,
                $cantidad, $precio_sql, $subtotal_sql, '$fecha_sql', 1)
             ON DUPLICATE KEY UPDATE
                id_cliente = VALUES(id_cliente),
                id_vendedor = VALUES(id_vendedor),
                cantidad = VALUES(cantidad),
                precio = VALUES(precio),
                total = VALUES(total),
                fecha = VALUES(fecha),
                habilitado = 1"
        );
    }
}

$datos = datos_entrada();
$accion = strtolower(texto($datos, 'accion', 'crear'));

if (!in_array($accion, ['crear', 'modificar', 'anular'], true)) {
    error_api('La acción no es válida.');
}

$id = entero($datos, 'id');

/* ------------------------------- ANULAR -------------------------------- */

$reponer_stock = booleano($datos, 'reponer_stock', 0);

if ($accion === 'anular') {
    if ($id === null || $id <= 0) {
        error_api('Falta el id de factura.');
    }

    mysqli_begin_transaction($com);
    $factura = mysqli_fetch_assoc(mysqli_query(
        $com,
        "SELECT id, numero, total, habilitado FROM facturacion
         WHERE id = $id FOR UPDATE"
    ));
    if ($factura === null) {
        emitir_fallar($com, 'La factura no existe.', 404);
    }

    if ($reponer_stock === 1) {
        $resultado = mysqli_query(
            $com,
            "SELECT id_producto, cantidad FROM detalle_facturacion
             WHERE id_facturacion = $id"
        );
        while ($fila = mysqli_fetch_assoc($resultado)) {
            emitir_reintegrar(
                $com,
                (int) $fila['id_producto'],
                (int) $fila['cantidad']
            );
        }
    }

    mysqli_query($com, "UPDATE facturacion SET habilitado = 0 WHERE id = $id");
    mysqli_query($com, "UPDATE ventas SET habilitado = 0 WHERE id_factura = $id");

    $numero = (string) ($factura['numero'] ?? '');
    if ($numero === '') {
        $numero = 'F-' . str_pad((string) $id, 6, '0', STR_PAD_LEFT);
    }
    registrar_historial(
        'Anular',
        'Factura',
        $id,
        'Factura ' . $numero . ' anulada'
            . ($reponer_stock === 1 ? ' (stock repuesto).' : '.')
    );
    mysqli_commit($com);

    exito('Factura anulada correctamente.', [
        'id' => $id,
        'numero' => $numero,
        'total' => (float) $factura['total'],
    ]);
}

/* ---------------------------- CREAR / MODIFICAR ------------------------- */

if ($accion === 'modificar' && ($id === null || $id <= 0)) {
    error_api('Falta el id de factura.');
}

$fecha = texto($datos, 'fecha', date('Y-m-d'));
if ($fecha === '') {
    $fecha = date('Y-m-d');
}
$fecha_obj = DateTime::createFromFormat('!Y-m-d', $fecha);
if ($fecha_obj === false || $fecha_obj->format('Y-m-d') !== $fecha) {
    error_api('La fecha no es válida.');
}

$id_cliente = entero($datos, 'id_cliente');
$id_vendedor = entero($datos, 'id_vendedor');
$descuento = decimal($datos, 'descuento', 0);
$observacion = texto($datos, 'observacion');

if ($id_cliente === null || $id_cliente <= 0) {
    error_api('Seleccioná un cliente válido.');
}
if ($id_vendedor === null || $id_vendedor <= 0) {
    error_api('Seleccioná un vendedor válido.');
}
if ($descuento < 0 || $descuento > 100) {
    error_api('El descuento debe estar entre 0 y 100.');
}

$cliente = mysqli_fetch_assoc(mysqli_query(
    $com,
    "SELECT id FROM cliente WHERE id = $id_cliente AND habilitado = 1 LIMIT 1"
));
if ($cliente === null) {
    error_api('El cliente no existe o está dado de baja.');
}

$vendedor = mysqli_fetch_assoc(mysqli_query(
    $com,
    "SELECT id FROM usuario WHERE id = $id_vendedor AND habilitado = 1 LIMIT 1"
));
if ($vendedor === null) {
    error_api('El vendedor no existe o está dado de baja.');
}

$items = $datos['items'] ?? [];
if (!is_array($items) || count($items) === 0) {
    error_api('La factura debe tener al menos un producto.');
}

$productos = [];
$vistos = [];
foreach ($items as $item) {
    if (!is_array($item)) {
        error_api('El detalle de la factura no es válido.');
    }

    $id_producto = entero($item, 'id_producto');
    $cantidad = entero($item, 'cantidad');
    $descuento_item = decimal($item, 'descuento', 0);

    if ($id_producto === null || $id_producto <= 0) {
        error_api('El producto no es válido.');
    }
    if ($cantidad === null || $cantidad < 1) {
        error_api('La cantidad debe ser al menos 1.');
    }
    if ($descuento_item < 0 || $descuento_item > 100) {
        error_api('El descuento del producto debe estar entre 0 y 100.');
    }

    $fila_producto = mysqli_fetch_assoc(mysqli_query(
        $com,
        "SELECT id, nombre, precio, habilitado FROM producto
         WHERE id = $id_producto LIMIT 1"
    ));
    if ($fila_producto === null || (int) $fila_producto['habilitado'] !== 1) {
        error_api('El producto no existe o está dado de baja.');
    }
    if (isset($vistos[$id_producto])) {
        error_api('El producto ' . $fila_producto['nombre'] . ' está repetido en la factura.');
    }
    $vistos[$id_producto] = true;

    $precio = (float) $fila_producto['precio'];
    $productos[] = [
        'id' => $id_producto,
        'nombre' => (string) $fila_producto['nombre'],
        'cantidad' => $cantidad,
        'descuento' => $descuento_item,
        'precio' => $precio,
        'subtotal' => round($precio * $cantidad * (1 - $descuento_item / 100), 2),
    ];
}

$subtotal = 0.0;
foreach ($productos as $producto) {
    $subtotal += (float) $producto['subtotal'];
}
$subtotal = round($subtotal, 2);
$total = round($subtotal * (1 - $descuento / 100), 2);

$fecha_sql = escapar($com, $fecha);
$observacion_sql = sql_texto_nulo($com, $observacion);
$descuento_sql = emitir_decimal_sql($descuento);
$subtotal_sql = emitir_decimal_sql($subtotal);
$total_sql = emitir_decimal_sql($total);

$ids_producto = [];
foreach ($productos as $producto) {
    $ids_producto[] = (int) $producto['id'];
}

mysqli_begin_transaction($com);

$anteriores = [];
if ($accion === 'modificar') {
    $factura = mysqli_fetch_assoc(mysqli_query(
        $com,
        "SELECT id, numero, habilitado FROM facturacion
         WHERE id = $id FOR UPDATE"
    ));
    if ($factura === null) {
        emitir_fallar($com, 'La factura no existe.', 404);
    }
    if ((int) $factura['habilitado'] !== 1) {
        emitir_fallar($com, 'La factura está anulada y no se puede modificar.', 409);
    }

    $resultado = mysqli_query(
        $com,
        "SELECT id_producto, cantidad FROM detalle_facturacion
         WHERE id_facturacion = $id"
    );
    while ($fila = mysqli_fetch_assoc($resultado)) {
        $anteriores[] = [
            'id' => (int) $fila['id_producto'],
            'cantidad' => (int) $fila['cantidad'],
        ];
        $ids_producto[] = (int) $fila['id_producto'];
    }
}

emitir_bloquear($com, $ids_producto);

// Primero devolvemos el stock de la factura que se está modificando.
foreach ($anteriores as $anterior) {
    emitir_reintegrar($com, $anterior['id'], $anterior['cantidad']);
}

// Luego verificamos stock con las cantidades ya reintegradas.
foreach ($productos as $producto) {
    if (emitir_stock($com, (int) $producto['id']) < (int) $producto['cantidad']) {
        emitir_fallar(
            $com,
            'Stock insuficiente para ' . $producto['nombre'] . '.',
            400
        );
    }
}

foreach ($productos as $producto) {
    emitir_descontar(
        $com,
        (int) $producto['id'],
        (int) $producto['cantidad']
    );
}

if ($accion === 'crear') {
    mysqli_query(
        $com,
        "INSERT INTO facturacion
            (fecha, id_cliente, id_vendedor, descuento, subtotal, total,
             observacion, habilitado)
         VALUES ('$fecha_sql', $id_cliente, $id_vendedor, $descuento_sql,
            $subtotal_sql, $total_sql, $observacion_sql, 1)"
    );
    $id_factura = mysqli_insert_id($com);
    $numero = 'F-' . str_pad((string) $id_factura, 6, '0', STR_PAD_LEFT);
    mysqli_query(
        $com,
        "UPDATE facturacion SET numero = CONCAT('F-', LPAD(id, 6, '0'))
         WHERE id = $id_factura"
    );
} else {
    $id_factura = $id;
    $numero = (string) ($factura['numero'] ?? '');
    if ($numero === '') {
        $numero = 'F-' . str_pad((string) $id_factura, 6, '0', STR_PAD_LEFT);
    }

    // Se reemplazan completamente los renglones de la factura.
    mysqli_query($com, "DELETE FROM detalle_facturacion WHERE id_facturacion = $id_factura");
    mysqli_query($com, "DELETE FROM ventas WHERE id_factura = $id_factura");

    mysqli_query(
        $com,
        "UPDATE facturacion SET fecha='$fecha_sql', id_cliente=$id_cliente,
            id_vendedor=$id_vendedor, descuento=$descuento_sql,
            subtotal=$subtotal_sql, total=$total_sql,
            observacion=$observacion_sql, habilitado=1
         WHERE id = $id_factura"
    );
}

emitir_guardar_detalle(
    $com,
    $id_factura,
    $fecha_sql,
    $id_cliente,
    $id_vendedor,
    $productos
);

$detalle = 'Factura ' . $numero . '. Total: ' . $total_sql . '.';
registrar_historial(
    $accion === 'crear' ? 'Crear' : 'Modificar',
    'Factura',
    $id_factura,
    $detalle
);

mysqli_commit($com);

$mensaje = $accion === 'crear'
    ? 'Factura emitida correctamente.'
    : 'Factura modificada correctamente.';

exito($mensaje, [
    'id' => $id_factura,
    'numero' => $numero,
    'total' => $total,
], $accion === 'crear' ? 201 : 200);
