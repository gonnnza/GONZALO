<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$sql = "SELECT u.id, u.nombre, u.apellido, u.dni, u.habilitado, u.usuario, u.edad,
        (SELECT t.telefono FROM contactoxtelefonos cxt
         JOIN telefonos t ON t.id = cxt.id_telefono
         WHERE cxt.id_contacto = u.id_contacto AND cxt.habilitado = 1
         LIMIT 1) AS telefono,
        (SELECT m.mail FROM contactoxmails cxm
         JOIN mails m ON m.id = cxm.id_mail
         WHERE cxm.id_contacto = u.id_contacto AND cxm.habilitado = 1
         LIMIT 1) AS email
     FROM usuarios u";

if (array_key_exists('id', $datos) && $datos['id'] !== '') {
    $id = entero($datos, 'id');
    if ($id === null || $id <= 0) {
        error_api('El id no es válido.');
    }
    $sql .= " WHERE u.id = $id";
}

$sql .= ' ORDER BY u.id';
$resultado = mysqli_query($com, $sql);
$filas = [];
while ($fila = mysqli_fetch_assoc($resultado)) {
    $filas[] = $fila;
}

$paginado = paginar_resultado($filas, $datos);
if ($paginado !== null) {
    responder($paginado);
}
echo json_encode($filas, JSON_UNESCAPED_UNICODE);
