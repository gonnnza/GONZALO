<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id_usuario = entero($datos, 'id_usuario');
$id_rol = entero($datos, 'id_rol');

if ($id_usuario === null || $id_usuario <= 0
    || $id_rol === null || $id_rol <= 0) {
    error_api('Indicá un usuario y un rol válidos.');
}

$existe = mysqli_query(
    $com,
    "SELECT 1 FROM usuxroles
     WHERE id_usuario = $id_usuario AND id_rol = $id_rol AND habilitado = 1
     LIMIT 1"
);
if (mysqli_num_rows($existe) > 0) {
    error_api('El usuario ya tiene asignado ese rol.', 409);
}

mysqli_query(
    $com,
    "INSERT INTO usuxroles (id_usuario, id_rol, habilitado)
     VALUES ($id_usuario, $id_rol, 1)"
);

exito('Rol asignado correctamente.', [
    'id' => mysqli_insert_id($com),
    'id_usuario' => $id_usuario,
    'id_rol' => $id_rol,
], 201);
