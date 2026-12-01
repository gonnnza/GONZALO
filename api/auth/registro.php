<?php
require_once __DIR__ . '/../db.php';

// Registro público: el primer usuario del sistema queda como Administrador y
// los siguientes como Empleado. Igual criterio que el proyecto de referencia.
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    error_api('Método no permitido.', 405);
}

$datos = datos_entrada();
$nombre = texto($datos, 'nombre');
$apellido = texto($datos, 'apellido');
$dni = texto($datos, 'dni');
$telefono = texto($datos, 'telefono');
$email = strtolower(texto($datos, 'email'));
$direccion = texto($datos, 'direccion');
$contrasenia = texto($datos, 'contrasena');

if ($nombre === '' || $dni === '' || $email === '' || $contrasenia === '') {
    error_api('Completá nombre, DNI, correo y contraseña.');
}
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    error_api('Ingresá un correo electrónico válido.');
}
if (strlen($contrasenia) < 6) {
    error_api('La contraseña debe tener al menos 6 caracteres.');
}

$total = (int) mysqli_fetch_row(
    mysqli_query($com, 'SELECT COUNT(*) FROM usuario')
)[0];
$nombre_rol = $total === 0 ? 'Administrador' : 'Empleado';

mysqli_begin_transaction($com);
try {
    $contrasena_sql = escapar($com, hashear_contrasenia($contrasenia));
    mysqli_query(
        $com,
        "INSERT INTO usuario
         (nombre, apellido, dni, telefono, email, direccion, habilitado, contrasenia)
         VALUES ('" . escapar($com, $nombre) . "', '"
            . escapar($com, $apellido) . "', '"
            . escapar($com, $dni) . "', "
            . sql_texto_nulo($com, $telefono) . ", '"
            . escapar($com, $email) . "', "
            . sql_texto_nulo($com, $direccion) . ", 1, '$contrasena_sql')"
    );
    $id_usuario = mysqli_insert_id($com);

    $fila_rol = mysqli_fetch_assoc(mysqli_query(
        $com,
        "SELECT id FROM rol WHERE nombre = '" . escapar($com, $nombre_rol) . "' LIMIT 1"
    ));
    if ($fila_rol !== null) {
        mysqli_query(
            $com,
            "INSERT INTO usuario_rol (id_usuario, id_rol)
             VALUES ($id_usuario, " . (int) $fila_rol['id'] . ")"
        );
    }

    mysqli_commit($com);
} catch (Throwable $error) {
    mysqli_rollback($com);
    throw $error;
}

exito('Usuario registrado correctamente.', [
    'id' => $id_usuario,
    'rol' => $nombre_rol,
], 201);
