<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();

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

$sql = "INSERT INTO producto (nombre, id_proveedor, precio, habilitado)
    VALUES ('$nombre_sql', $id_proveedor_sql, $precio, $habilitado)";
mysqli_query($com, $sql);

exito('Producto creado correctamente.', ['id' => mysqli_insert_id($com)], 201);
