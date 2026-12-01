<?php
require_once __DIR__ . '/../db.php';

// Recuperación sin token: se verifica correo (o DNI) junto con el DNI.
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    error_api('Método no permitido.', 405);
}

$datos = datos_entrada();
$usuario = strtolower(texto($datos, 'usuario'));
$dni = texto($datos, 'dni');
$contrasenia = texto($datos, 'contrasena');

if ($usuario === '' || $dni === '') {
    error_api('Ingresá el correo y el DNI del usuario.', 400);
}
if (strlen($contrasenia) < 6) {
    error_api('La contraseña debe tener al menos 6 caracteres.');
}

$usuario_sql = escapar($com, $usuario);
$dni_sql = escapar($com, $dni);
$fila = mysqli_fetch_assoc(mysqli_query(
    $com,
    "SELECT id, contrasenia FROM usuario
     WHERE (LOWER(email) = '$usuario_sql' OR dni = '$dni_sql')
       AND dni = '$dni_sql' AND habilitado = 1
     LIMIT 1"
));

if ($fila === null) {
    error_api('No se encontró un usuario con ese correo y DNI.', 404);
}

$hash = escapar($com, hashear_contrasenia($contrasenia));
mysqli_query(
    $com,
    "UPDATE usuario SET contrasenia = '$hash' WHERE id = " . (int) $fila['id']
);

exito('Contraseña actualizada correctamente.');
