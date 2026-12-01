<?php
require_once __DIR__ . '/db.php';

$datos = datos_entrada();

$sql = "SELECT v.id, COALESCE(p.nombre, 'Producto') AS producto,
        COALESCE(p.categoria, '') AS categoria, v.precio, v.cantidad,
        v.fecha, v.id_factura,
        COALESCE(v.total, ROUND(v.precio * v.cantidad, 2)) AS facturacion
    FROM ventas v
    LEFT JOIN productos p ON p.id = v.id_producto
    WHERE v.habilitado = 1
    ORDER BY v.fecha DESC, v.id DESC";

$resultado = mysqli_query($com, $sql);
$filas = [];
while ($fila = mysqli_fetch_assoc($resultado)) {
    $filas[] = $fila;
}

$paginado = paginar_resultado($filas, $datos);
if ($paginado !== null) {
    responder($paginado);
}
echo json_encode($filas, JSON_UNESCAPED_UNICODE);
