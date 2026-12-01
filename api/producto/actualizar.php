<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de producto.');
}

$nombre = texto($datos, 'nombre');
$id_proveedor = entero_nulo($datos, 'id_proveedor');
$precio = decimal($datos, 'precio');
$habilitado = booleano($datos, 'habilitado');

if ($nombre === '') {
    error_api('Completá el campo nombre.');
}

if ($precio < 0) {
    error_api('El campo precio no es válido.');
}

$nombre_sql = escapar($com, $nombre);
$id_proveedor_sql = sql_entero_nulo($id_proveedor);

$sql = "UPDATE producto SET nombre='$nombre_sql', id_proveedor=$id_proveedor_sql, precio=$precio, habilitado=$habilitado WHERE id = $id";
mysqli_query($com, $sql);

exito('Producto actualizado correctamente.', ['actualizados' => mysqli_affected_rows($com)]);
