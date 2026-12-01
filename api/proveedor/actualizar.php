<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de proveedor.');
}

$nombre = texto($datos, 'nombre');
$telefono = texto($datos, 'telefono');
$email = texto($datos, 'email');
$direccion = texto($datos, 'direccion');
$habilitado = booleano($datos, 'habilitado');

if ($nombre === '') {
    error_api('Completá el campo nombre.');
}

$nombre_sql = escapar($com, $nombre);
$telefono_sql = sql_texto_nulo($com, $telefono);
$email_sql = sql_texto_nulo($com, $email);
$direccion_sql = sql_texto_nulo($com, $direccion);

$sql = "UPDATE proveedor SET nombre='$nombre_sql', telefono=$telefono_sql, email=$email_sql, direccion=$direccion_sql, habilitado=$habilitado WHERE id = $id";
mysqli_query($com, $sql);

exito('Proveedor actualizado correctamente.', ['actualizados' => mysqli_affected_rows($com)]);
