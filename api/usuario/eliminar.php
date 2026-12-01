<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de usuario.');
}

mysqli_query($com, "UPDATE usuario SET habilitado = 0 WHERE id = $id");
registrar_historial('Eliminar', 'Usuario', $id, 'Usuario dado de baja.');

exito('Usuario dado de baja correctamente.', [
    'bajas' => mysqli_affected_rows($com),
]);
