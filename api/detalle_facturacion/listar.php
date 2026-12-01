<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$sql = 'SELECT * FROM detalle_facturacion';

$condiciones = [];
if (array_key_exists('id', $datos) && $datos['id'] !== '') {
    $id = entero($datos, 'id');
    if ($id === null || $id <= 0) {
        error_api('El id no es válido.');
    }
    $condiciones[] = "id = $id";
}
if (array_key_exists('id_facturacion', $datos) && $datos['id_facturacion'] !== '') {
    $id_factura = entero($datos, 'id_facturacion');
    if ($id_factura === null || $id_factura <= 0) {
        error_api('El id de facturación no es válido.');
    }
    $condiciones[] = "id_facturacion = $id_factura";
}
if ($condiciones !== []) {
    $sql .= ' WHERE ' . implode(' AND ', $condiciones);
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
