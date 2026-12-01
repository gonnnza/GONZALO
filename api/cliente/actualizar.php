<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de cliente.');
}

$nombre = texto($datos, 'nombre');
$apellido = texto($datos, 'apellido');
$dni = texto($datos, 'dni');
$telefono = texto($datos, 'telefono');
$email = strtolower(texto($datos, 'email'));
$direccion = texto($datos, 'direccion');
$ciudad = texto($datos, 'ciudad');
$provincia = texto($datos, 'provincia');
$codigo_postal = texto($datos, 'codigo_postal');
$pais = texto($datos, 'pais');
$habilitado = booleano($datos, 'habilitado');

$edad = null;
if (array_key_exists('edad', $datos) && $datos['edad'] !== ''
    && $datos['edad'] !== null && !is_array($datos['edad'])) {
    if (!is_numeric($datos['edad'])) {
        error_api('El campo edad no es válido.');
    }
    $edad = (int) $datos['edad'];
    if ($edad < 0 || $edad > 120) {
        error_api('El campo edad no es válido.');
    }
}

if ($nombre === '' || $dni === '') {
    error_api('Nombre y DNI son obligatorios.');
}

if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    error_api('Ingresá un correo electrónico válido.');
}

$nombre_sql = escapar($com, $nombre);
$dni_sql = escapar($com, $dni);

$duplicado = mysqli_query(
    $com,
    "SELECT id FROM cliente WHERE dni = '$dni_sql' AND id <> $id LIMIT 1"
);
if (mysqli_num_rows($duplicado) > 0) {
    error_api('Ya existe un cliente con ese DNI.', 409);
}

$apellido_sql = "'" . escapar($com, $apellido) . "'";
$telefono_sql = sql_texto_nulo($com, $telefono);
$email_sql = sql_texto_nulo($com, $email);
$direccion_sql = sql_texto_nulo($com, $direccion);
$ciudad_sql = sql_texto_nulo($com, $ciudad);
$provincia_sql = sql_texto_nulo($com, $provincia);
$codigo_postal_sql = sql_texto_nulo($com, $codigo_postal);
$pais_sql = sql_texto_nulo($com, $pais);
$edad_sql = sql_entero_nulo($edad);

$sql = "UPDATE cliente SET nombre='$nombre_sql', apellido=$apellido_sql,
    dni='$dni_sql', telefono=$telefono_sql, email=$email_sql,
    direccion=$direccion_sql, ciudad=$ciudad_sql, provincia=$provincia_sql,
    codigo_postal=$codigo_postal_sql, pais=$pais_sql, edad=$edad_sql,
    habilitado=$habilitado WHERE id = $id";
mysqli_query($com, $sql);

registrar_historial(
    'Modificar',
    'Cliente',
    $id,
    'Datos del cliente ' . $nombre . ' ' . $apellido . ' actualizados.'
);

exito('Cliente actualizado correctamente.', [
    'actualizados' => mysqli_affected_rows($com),
]);
