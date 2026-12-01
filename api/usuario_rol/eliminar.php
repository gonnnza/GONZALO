<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id_usuario = entero($datos, 'id_usuario');
$id_rol = entero($datos, 'id_rol');

if ($id_usuario === null || $id_usuario <= 0
    || $id_rol === null || $id_rol <= 0) {
    error_api('Indicá un usuario y un rol válidos.');
}

mysqli_query(
    $com,
    "UPDATE usuxroles SET habilitado = 0
     WHERE id_usuario = $id_usuario AND id_rol = $id_rol"
);

exito('Asignación eliminada correctamente.', [
    'eliminados' => mysqli_affected_rows($com),
]);
