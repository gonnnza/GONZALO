<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de rol.');
}

mysqli_query($com, "DELETE FROM roles WHERE id = $id");
exito('Rol eliminado correctamente.', [
    'eliminados' => mysqli_affected_rows($com),
]);
