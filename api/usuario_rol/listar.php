<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$sql = 'SELECT id, id_usuario, id_rol, habilitado FROM usuxroles';
$condiciones = ['habilitado = 1'];

$id_usuario = entero($datos, 'id_usuario');
if ($id_usuario !== null) {
    $condiciones[] = 'id_usuario = ' . $id_usuario;
}

$id_rol = entero($datos, 'id_rol');
if ($id_rol !== null) {
    $condiciones[] = 'id_rol = ' . $id_rol;
}

if ($condiciones !== []) {
    $sql .= ' WHERE ' . implode(' AND ', $condiciones);
}

$sql .= ' ORDER BY id_usuario, id_rol';
$resultado = mysqli_query($com, $sql);
$filas = [];
while ($fila = mysqli_fetch_assoc($resultado)) {
    $filas[] = $fila;
}

$paginado = paginar_resultado($filas, $datos);
if ($paginado !== null) {
    responder($paginado);
}
echo json_encode($filas, JSON_UNESCAPED_UNICODE);
