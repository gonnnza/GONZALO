<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = isset($_GET['id']) ? (int) $_GET['id'] : entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('El id no es válido.', 400);
}

mysqli_query($com, "UPDATE usuarios SET habilitado = 0 WHERE id = $id");
exito('Usuario deshabilitado.', ['id' => $id]);
