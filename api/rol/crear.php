<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();

$nombre = texto($datos, 'nombre');
$habilitado = booleano($datos, 'habilitado');

if ($nombre === '') {
    error_api('Completá el campo nombre.');
}

$nombre_sql = escapar($com, $nombre);

$sql = "INSERT INTO roles (nombre, habilitado)
    VALUES ('$nombre_sql', $habilitado)";
mysqli_query($com, $sql);

exito('Rol creado correctamente.', ['id' => mysqli_insert_id($com)], 201);
