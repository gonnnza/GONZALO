<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();

$id_facturacion = entero($datos, 'id_facturacion');
$id_producto = entero($datos, 'id_producto');
$cantidad = entero($datos, 'cantidad');
$precio_unitario = decimal($datos, 'precio_unitario');

if ($id_facturacion === null || $id_facturacion < 1) {
    error_api('El campo id facturacion no es válido.');
}

if ($id_producto === null || $id_producto < 1) {
    error_api('El campo id producto no es válido.');
}

if ($cantidad === null || $cantidad < 1) {
    error_api('El campo cantidad no es válido.');
}

if ($precio_unitario < 0) {
    error_api('El campo precio unitario no es válido.');
}

$sql = "INSERT INTO detalle_facturacion (id_facturacion, id_producto, cantidad, precio_unitario)
    VALUES ($id_facturacion, $id_producto, $cantidad, $precio_unitario)";
mysqli_query($com, $sql);

exito('Detalle de facturación creado correctamente.', ['id' => mysqli_insert_id($com)], 201);
