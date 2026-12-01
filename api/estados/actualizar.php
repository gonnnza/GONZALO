<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();

$id = entero($datos, 'id');
$estado = texto($datos, 'estado');
$habilitado = booleano($datos, 'habilitado');

if ($id === null || $id <= 0) {
    error_api('El id no es válido.');
}

$estado_sql = escapar($com, $estado);

$sql = "UPDATE estados SET estado = '$estado_sql', habilitado = $habilitado WHERE id = $id";
mysqli_query($com, $sql);

exito('Estado actualizado correctamente.');
