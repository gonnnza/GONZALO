<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();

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
    "SELECT id FROM cliente WHERE dni = '$dni_sql' LIMIT 1"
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

$sql = "INSERT INTO cliente
    (nombre, apellido, dni, telefono, email, direccion, ciudad,
     provincia, codigo_postal, pais, edad, habilitado)
    VALUES ('$nombre_sql', $apellido_sql, '$dni_sql', $telefono_sql,
        $email_sql, $direccion_sql, $ciudad_sql, $provincia_sql,
        $codigo_postal_sql, $pais_sql, $edad_sql, $habilitado)";
mysqli_query($com, $sql);

$id_cliente = mysqli_insert_id($com);
registrar_historial(
    'Crear',
    'Cliente',
    $id_cliente,
    'Cliente ' . $nombre . ' ' . $apellido . ' (DNI ' . $dni . ').'
);

exito('Cliente creado correctamente.', ['id' => $id_cliente], 201);
