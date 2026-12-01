<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de proveedor.');
}

mysqli_query($com, "UPDATE proveedor SET habilitado = 0 WHERE id = $id");
registrar_historial('Eliminar', 'Proveedor', $id, 'Proveedor dado de baja.');

exito('Proveedor dado de baja correctamente.', [
    'bajas' => mysqli_affected_rows($com),
]);
