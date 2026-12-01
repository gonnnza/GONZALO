<?php
require_once __DIR__ . '/db.php';

$datos = datos_entrada();
$metodo = $_SERVER['REQUEST_METHOD'] ?? 'GET';

function configuracion_fila($com): array
{
    $resultado = mysqli_query(
        $com,
        'SELECT nombre, cuit, direccion, telefono, email
         FROM configuracion_negocio WHERE id = 1 LIMIT 1'
    );
    $fila = mysqli_fetch_assoc($resultado);
    return is_array($fila) ? $fila : [
        'nombre' => 'Mi negocio',
        'cuit' => '',
        'direccion' => '',
        'telefono' => '',
        'email' => '',
    ];
}

if ($metodo === 'POST') {
    $nombre = texto($datos, 'nombre');
    $cuit = texto($datos, 'cuit');
    $direccion = texto($datos, 'direccion');
    $telefono = texto($datos, 'telefono');
    $email = strtolower(texto($datos, 'email'));

    if ($nombre === '' || $cuit === '' || $direccion === ''
        || $telefono === '' || $email === '') {
        error_api('Todos los campos son obligatorios.');
    }

    if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        error_api('Ingresá un correo electrónico válido.');
    }

    $nombre_sql = escapar($com, $nombre);
    $cuit_sql = escapar($com, $cuit);
    $direccion_sql = escapar($com, $direccion);
    $telefono_sql = escapar($com, $telefono);
    $email_sql = escapar($com, $email);

    mysqli_query(
        $com,
        "INSERT INTO configuracion_negocio
            (id, nombre, cuit, direccion, telefono, email)
         VALUES (1, '$nombre_sql', '$cuit_sql', '$direccion_sql',
            '$telefono_sql', '$email_sql')
         ON DUPLICATE KEY UPDATE
            nombre = VALUES(nombre), cuit = VALUES(cuit),
            direccion = VALUES(direccion), telefono = VALUES(telefono),
            email = VALUES(email)"
    );

    registrar_historial(
        'Modificar',
        'Configuración',
        1,
        'Datos del negocio actualizados.'
    );

    exito('Configuración actualizada correctamente.');
}

$fila = configuracion_fila($com);

// Si no existe la fila (por ejemplo, una base creada antes de esta tabla),
// la creamos con valores por defecto para que el formulario nunca falle.
mysqli_query(
    $com,
    "INSERT IGNORE INTO configuracion_negocio
        (id, nombre, cuit, direccion, telefono, email)
     VALUES (1, 'Mi negocio', '', '', '', '')"
);

responder($fila);
