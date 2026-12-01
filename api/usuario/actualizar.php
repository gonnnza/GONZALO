<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('El id no es válido.', 400);
}

$campos = [];
if (array_key_exists('nombre', $datos)) {
    $campos[] = "nombre = '" . escapar($com, texto($datos, 'nombre')) . "'";
}
if (array_key_exists('apellido', $datos)) {
    $campos[] = "apellido = '" . escapar($com, texto($datos, 'apellido')) . "'";
}
if (array_key_exists('dni', $datos)) {
    $campos[] = "dni = '" . escapar($com, texto($datos, 'dni')) . "'";
}
if (array_key_exists('habilitado', $datos)) {
    $campos[] = "habilitado = " . (int) $datos['habilitado'];
}
if (array_key_exists('contrasenia', $datos) || array_key_exists('contrasena', $datos)) {
    $c = texto($datos, 'contrasenia') ?: texto($datos, 'contrasena');
    if ($c !== '') {
        $campos[] = "contrasena = '" . escapar($com, hashear_contrasenia($c)) . "'";
    }
}

if (empty($campos)) {
    error_api('No hay campos para actualizar.', 400);
}

$sql = "UPDATE usuarios SET " . implode(', ', $campos) . " WHERE id = $id";
mysqli_query($com, $sql);

exito('Usuario actualizado.', ['id' => $id]);
