<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de estado.');
}

$estado = texto($datos, 'estado');
$habilitado = booleano($datos, 'habilitado');

if ($estado === '') {
    error_api('Completá el campo estado.');
}

$estado_sql = escapar($com, $estado);

$sql = "UPDATE estado SET estado='$estado_sql', habilitado=$habilitado WHERE id = $id";
mysqli_query($com, $sql);

exito('Estado actualizado correctamente.', ['actualizados' => mysqli_affected_rows($com)]);
