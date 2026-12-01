<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de cliente.');
}

mysqli_query($com, "UPDATE cliente SET habilitado = 0 WHERE id = $id");
registrar_historial('Eliminar', 'Cliente', $id, 'Cliente dado de baja.');

exito('Cliente dado de baja correctamente.', [
    'bajas' => mysqli_affected_rows($com),
]);
