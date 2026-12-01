<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();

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

if ($contrasenia === '' || strlen($contrasenia) < 6) {
    error_api('La contraseña debe tener al menos 6 caracteres.');
}

$email_sql = escapar($com, $email);
$dni_sql = escapar($com, $dni);

$duplicado = mysqli_query(
    $com,
    "SELECT id FROM usuario
     WHERE email = '$email_sql' OR dni = '$dni_sql'
     LIMIT 1"
);
if (mysqli_num_rows($duplicado) > 0) {
    error_api('Ya existe un usuario con ese correo o DNI.', 409);
}

$nombre_sql = escapar($com, $nombre);
$apellido_sql = escapar($com, $apellido);
$telefono_sql = sql_texto_nulo($com, $telefono);
$direccion_sql = sql_texto_nulo($com, $direccion);
$contrasenia_sql = "'" . escapar($com, hashear_contrasenia($contrasenia)) . "'";

$sql = "INSERT INTO usuario
    (nombre, apellido, dni, telefono, email, direccion, habilitado, contrasenia)
    VALUES ('$nombre_sql', '$apellido_sql', '$dni_sql', $telefono_sql,
        '$email_sql', $direccion_sql, $habilitado, $contrasenia_sql)";
mysqli_query($com, $sql);

exito('Usuario creado correctamente.', [
    'id' => mysqli_insert_id($com),
], 201);
