<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de detalle de facturación.');
}

mysqli_query($com, "DELETE FROM detalle_facturacion WHERE id = $id");
exito('Detalle de facturación eliminado correctamente.', [
    'eliminados' => mysqli_affected_rows($com),
]);
