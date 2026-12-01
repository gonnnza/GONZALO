<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id_usuario = entero($datos, 'id_usuario');
$id_rol = entero($datos, 'id_rol');

if ($id_usuario === null || $id_usuario <= 0
    || $id_rol === null || $id_rol <= 0) {
    error_api('Indicá el usuario y el rol actuales.');
}

$nuevo_id_usuario = entero($datos, 'nuevo_id_usuario', $id_usuario);
$nuevo_id_rol = entero($datos, 'nuevo_id_rol', $id_rol);

if ($nuevo_id_usuario === null || $nuevo_id_usuario <= 0
    || $nuevo_id_rol === null || $nuevo_id_rol <= 0) {
    error_api('Los nuevos valores de usuario y rol no son válidos.');
}

mysqli_query(
    $com,
    "UPDATE usuario_rol
     SET id_usuario = $nuevo_id_usuario, id_rol = $nuevo_id_rol
     WHERE id_usuario = $id_usuario AND id_rol = $id_rol"
);

exito('Asignación actualizada correctamente.', [
    'actualizados' => mysqli_affected_rows($com),
]);
