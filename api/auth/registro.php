<?php
require_once __DIR__ . '/../db.php';

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    error_api('Método no permitido.', 405);
}

$datos = datos_entrada();
$nombre = texto($datos, 'nombre');
$apellido = texto($datos, 'apellido');
$dni = texto($datos, 'dni');
$email = strtolower(texto($datos, 'email'));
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
    mysqli_query($com, 'SELECT COUNT(*) FROM usuarios')
)[0];
$nombre_rol = $total === 0 ? 'Administrador' : 'Empleado';

mysqli_begin_transaction($com);
try {
    // Crear contacto y ubicación vacíos
    mysqli_query($com, "INSERT INTO usuarioxcontactos (id_usuario, habilitado) VALUES (NULL, 1)");
    $id_contacto = mysqli_insert_id($com);
    mysqli_query($com, "INSERT INTO ubicaciones (id_localidad, habilitado) VALUES (NULL, 1)");
    $id_ubicacion = mysqli_insert_id($com);
    mysqli_query($com, "INSERT INTO usuarioxubicaciones (id_usuario, id_ubicacion, habilitado) VALUES (NULL, $id_ubicacion, 1)");
    $id_uxu = mysqli_insert_id($com);

    $hash = escapar($com, hashear_contrasenia($contrasenia));
    $nombre_sql = escapar($com, $nombre);
    $apellido_sql = escapar($com, $apellido);
    $dni_sql = escapar($com, $dni);
    $email_sql = escapar($com, $email);

    mysqli_query(
        $com,
        "INSERT INTO usuarios (nombre, apellido, dni, id_ubicacion, id_contacto, habilitado, usuario, contrasena)
         VALUES ('$nombre_sql', '$apellido_sql', '$dni_sql', $id_uxu, $id_contacto, 1, '$email_sql', '$hash')"
    );
    $id_usuario = mysqli_insert_id($com);

    mysqli_query($com, "UPDATE usuarioxcontactos SET id_usuario = $id_usuario WHERE id = $id_contacto");
    mysqli_query($com, "UPDATE usuarioxubicaciones SET id_usuario = $id_usuario WHERE id = $id_uxu");

    $fila_rol = mysqli_fetch_assoc(mysqli_query(
        $com,
        "SELECT id FROM roles WHERE nombre = '" . escapar($com, $nombre_rol) . "' LIMIT 1"
    ));
    if ($fila_rol !== null) {
        $id_rol = (int) $fila_rol['id'];
        mysqli_query($com, "INSERT INTO usuxroles (id_usuario, id_rol, habilitado) VALUES ($id_usuario, $id_rol, 1)");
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
