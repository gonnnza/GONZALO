<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();

$estado = texto($datos, 'estado');
$habilitado = booleano($datos, 'habilitado');

if ($estado === '') {
    error_api('Completá el campo estado.');
}

$estado_sql = escapar($com, $estado);

$sql = "INSERT INTO estados (estado, habilitado)
    VALUES ('$estado_sql', $habilitado)";
mysqli_query($com, $sql);

exito('Estado creado correctamente.', ['id' => mysqli_insert_id($com)], 201);
