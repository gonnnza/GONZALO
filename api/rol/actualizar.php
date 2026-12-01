<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de rol.');
}

$nombre = texto($datos, 'nombre');
$habilitado = booleano($datos, 'habilitado');

if ($nombre === '') {
    error_api('Completá el campo nombre.');
}

$nombre_sql = escapar($com, $nombre);

$sql = "UPDATE roles SET nombre='$nombre_sql', habilitado=$habilitado WHERE id = $id";
mysqli_query($com, $sql);

exito('Rol actualizado correctamente.', ['actualizados' => mysqli_affected_rows($com)]);
