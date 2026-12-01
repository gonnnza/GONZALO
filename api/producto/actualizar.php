<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('El id no es válido.', 400);
}

$campos = [];
if (array_key_exists('nombre', $datos)) {
    $campos[] = "nombre = '" . escapar($com, texto($datos, 'nombre')) . "'";
}
if (array_key_exists('precio', $datos)) {
    $campos[] = "precio = " . (float) $datos['precio'];
}
if (array_key_exists('id_estado', $datos)) {
    $campos[] = "id_estado = " . (int) $datos['id_estado'];
}
if (array_key_exists('habilitado', $datos)) {
    $campos[] = "habilitado = " . (int) $datos['habilitado'];
}

if (empty($campos)) {
    error_api('No hay campos para actualizar.', 400);
}

$sql = "UPDATE productos SET " . implode(', ', $campos) . " WHERE id = $id";
mysqli_query($com, $sql);

exito('Producto actualizado.', ['id' => $id]);
