<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();

$fecha = texto($datos, 'fecha', date('Y-m-d'));
$id_usuario = entero_nulo($datos, 'id_usuario');
$id_cliente = entero_nulo($datos, 'id_cliente');
$id_estado = entero_nulo($datos, 'id_estado');
$total = decimal($datos, 'total');
$habilitado = booleano($datos, 'habilitado');

if ($fecha === '') {
    $fecha = date('Y-m-d');
}

if ($total < 0) {
    error_api('El campo total no es válido.');
}

$fecha_sql = escapar($com, $fecha);
$id_usuario_sql = sql_entero_nulo($id_usuario);
$id_cliente_sql = sql_entero_nulo($id_cliente);
$id_estado_sql = sql_entero_nulo($id_estado);

$sql = "INSERT INTO facturas (fecha, id_usuario, id_cliente, id_estado, total, habilitado)
    VALUES ('$fecha_sql', $id_usuario_sql, $id_cliente_sql, $id_estado_sql, $total, $habilitado)";
mysqli_query($com, $sql);

exito('Factura creada correctamente.', ['id' => mysqli_insert_id($com)], 201);
