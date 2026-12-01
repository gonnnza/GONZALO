<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();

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

$sql = "INSERT INTO proveedor (nombre, telefono, email, direccion, habilitado)
    VALUES ('$nombre_sql', $telefono_sql, $email_sql, $direccion_sql, $habilitado)";
mysqli_query($com, $sql);

exito('Proveedor creado correctamente.', ['id' => mysqli_insert_id($com)], 201);
