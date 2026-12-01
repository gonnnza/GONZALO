<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$sql = 'SELECT id, nombre, id_proveedor, precio, id_estado, id_ubicacion, habilitado FROM productos';

if (array_key_exists('id', $datos) && $datos['id'] !== '') {
    $id = entero($datos, 'id');
    if ($id === null || $id <= 0) {
        error_api('El id no es válido.');
    }
    $sql .= " WHERE id = $id";
}

$sql .= ' ORDER BY id';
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
