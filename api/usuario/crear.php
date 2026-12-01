<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$nombre = texto($datos, 'nombre');
$apellido = texto($datos, 'apellido');
$dni = texto($datos, 'dni');
$usuario = texto($datos, 'usuario') ?: texto($datos, 'email');
$contrasena = texto($datos, 'contrasenia') ?: texto($datos, 'contrasena');
$habilitado = array_key_exists('habilitado', $datos) ? (int) $datos['habilitado'] : 1;

if ($nombre === '' || $dni === '') {
    error_api('Nombre y DNI son obligatorios.', 400);
}

// Crear contacto (telefono/mail se agregan por separado)
mysqli_query($com, "INSERT INTO usuarioxcontactos (id_usuario, habilitado) VALUES (NULL, 1)");
$id_contacto = mysqli_insert_id($com);

// Crear ubicación vacía
mysqli_query($com, "INSERT INTO ubicaciones (id_localidad, habilitado) VALUES (NULL, 1)");
$id_ubicacion = mysqli_insert_id($com);
mysqli_query($com, "INSERT INTO usuarioxubicaciones (id_usuario, id_ubicacion, habilitado) VALUES (NULL, $id_ubicacion, 1)");
$id_uxu = mysqli_insert_id($com);

$hash = hashear_contrasenia($contrasena ?: 'admin123');
$nombre_sql = "'" . escapar($com, $nombre) . "'";
$apellido_sql = "'" . escapar($com, $apellido) . "'";
$dni_sql = "'" . escapar($com, $dni) . "'";
$usuario_sql = "'" . escapar($com, $usuario) . "'";
$hash_sql = "'" . escapar($com, $hash) . "'";

mysqli_query(
    $com,
    "INSERT INTO usuarios (nombre, apellido, dni, id_ubicacion, id_contacto, habilitado, usuario, contrasena)
     VALUES ($nombre_sql, $apellido_sql, $dni_sql, $id_uxu, $id_contacto, $habilitado, $usuario_sql, $hash_sql)"
);
$id = mysqli_insert_id($com);

// Vincular contacto/ubicación al usuario
mysqli_query($com, "UPDATE usuarioxcontactos SET id_usuario = $id WHERE id = $id_contacto");
mysqli_query($com, "UPDATE usuarioxubicaciones SET id_usuario = $id WHERE id = $id_uxu");

exito('Usuario creado.', ['id' => $id]);
