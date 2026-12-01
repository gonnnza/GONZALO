<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();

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


$sql = "INSERT INTO producto_cantidad (id_producto, id_estado, cantidad, habilitado)
    VALUES ($id_producto, $id_estado, $cantidad, $habilitado)";
mysqli_query($com, $sql);

exito('Registro de stock creado correctamente.', ['id' => mysqli_insert_id($com)], 201);
