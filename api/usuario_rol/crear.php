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
    "SELECT 1 FROM usuario_rol
     WHERE id_usuario = $id_usuario AND id_rol = $id_rol
     LIMIT 1"
);
if (mysqli_num_rows($existe) > 0) {
    error_api('El usuario ya tiene asignado ese rol.', 409);
}

mysqli_query(
    $com,
    "INSERT INTO usuario_rol (id_usuario, id_rol)
     VALUES ($id_usuario, $id_rol)"
);

exito('Rol asignado correctamente.', [
    'id_usuario' => $id_usuario,
    'id_rol' => $id_rol,
], 201);
