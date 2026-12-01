<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de registro de stock.');
}

$id_producto = entero($datos, 'id_producto');
$id_estado = entero($datos, 'id_estado');
$cantidad = entero($datos, 'cantidad');
$habilitado = booleano($datos, 'habilitado');

if ($id_producto === null || $id_producto < 1) {
    error_api('El campo id producto no es válido.');
}

if ($id_estado === null || $id_estado < 1) {
    error_api('El campo id estado no es válido.');
}

if ($cantidad === null || $cantidad < 0) {
    error_api('El campo cantidad no es válido.');
}


$sql = "UPDATE producto_cantidad SET id_producto=$id_producto, id_estado=$id_estado, cantidad=$cantidad, habilitado=$habilitado WHERE id = $id";
mysqli_query($com, $sql);

exito('Registro de stock actualizado correctamente.', ['actualizados' => mysqli_affected_rows($com)]);
