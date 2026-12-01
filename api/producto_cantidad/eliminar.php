<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de registro de stock.');
}

mysqli_query($com, "DELETE FROM producto_cantidad WHERE id = $id");
exito('Registro de stock eliminado correctamente.', [
    'eliminados' => mysqli_affected_rows($com),
]);
