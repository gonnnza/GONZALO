<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id del usuario.');
}

$nombre = texto($datos, 'nombre');
$apellido = texto($datos, 'apellido');
$dni = texto($datos, 'dni');
$telefono = texto($datos, 'telefono');
$email = strtolower(texto($datos, 'email'));
$direccion = texto($datos, 'direccion');
$habilitado = booleano($datos, 'habilitado');
$contrasenia = texto($datos, 'contrasenia');

if ($nombre === '' || $apellido === '' || $dni === '') {
    error_api('Nombre, apellido y DNI son obligatorios.');
}

if ($email === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    error_api('Ingresá un correo electrónico válido.');
}

$email_sql = escapar($com, $email);
$dni_sql = escapar($com, $dni);

$duplicado = mysqli_query(
    $com,
    "SELECT id FROM usuario
     WHERE (email = '$email_sql' OR dni = '$dni_sql')
       AND id <> $id
     LIMIT 1"
);
if (mysqli_num_rows($duplicado) > 0) {
    error_api('Ya existe otro usuario con ese correo o DNI.', 409);
}

$nombre_sql = escapar($com, $nombre);
$apellido_sql = escapar($com, $apellido);
$telefono_sql = sql_texto_nulo($com, $telefono);
$direccion_sql = sql_texto_nulo($com, $direccion);

$sql = "UPDATE usuario SET
    nombre='$nombre_sql',
    apellido='$apellido_sql',
    dni='$dni_sql',
    telefono=$telefono_sql,
    email='$email_sql',
    direccion=$direccion_sql,
    habilitado=$habilitado";

if ($contrasenia !== '') {
    if (strlen($contrasenia) < 6) {
        error_api('La contraseña debe tener al menos 6 caracteres.');
    }
    $sql .= ", contrasenia='"
        . escapar($com, hashear_contrasenia($contrasenia)) . "'";
}

$sql .= " WHERE id = $id";
mysqli_query($com, $sql);

exito('Usuario actualizado correctamente.', [
    'actualizados' => mysqli_affected_rows($com),
]);
