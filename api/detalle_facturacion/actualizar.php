<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de detalle de facturación.');
}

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

$sql = "UPDATE detalle_facturacion SET id_facturacion=$id_facturacion, id_producto=$id_producto, cantidad=$cantidad, precio_unitario=$precio_unitario WHERE id = $id";
mysqli_query($com, $sql);

exito('Detalle de facturación actualizado correctamente.', ['actualizados' => mysqli_affected_rows($com)]);
