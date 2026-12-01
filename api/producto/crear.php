<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$nombre = texto($datos, 'nombre');
$precio = array_key_exists('precio', $datos) ? (float) $datos['precio'] : 0;
$id_estado = array_key_exists('id_estado', $datos) ? (int) $datos['id_estado'] : null;
$habilitado = array_key_exists('habilitado', $datos) ? (int) $datos['habilitado'] : 1;

if ($nombre === '') {
    error_api('El nombre es obligatorio.', 400);
}

$nombre_sql = "'" . escapar($com, $nombre) . "'";
$precio_sql = $precio;
$estado_sql = $id_estado ? $id_estado : 'NULL';

mysqli_query(
    $com,
    "INSERT INTO productos (nombre, precio, id_estado, habilitado) VALUES ($nombre_sql, $precio_sql, $estado_sql, $habilitado)"
);
$id = mysqli_insert_id($com);

exito('Producto creado.', ['id' => $id]);
