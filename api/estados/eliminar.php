<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de estado.');
}

// Los registros de stock que usan este estado no impiden la baja lógica.
$usado = mysqli_query(
    $com,
    "SELECT 1 FROM producto_cantidad WHERE id_estado = $id LIMIT 1"
);
$en_uso = mysqli_num_rows($usado) > 0;

mysqli_query($com, "UPDATE estado SET habilitado = 0 WHERE id = $id");
registrar_historial(
    'Eliminar',
    'Estado',
    $id,
    $en_uso
        ? 'Estado dado de baja (era usado por registros de stock).'
        : 'Estado dado de baja.'
);

exito('Estado dado de baja correctamente.', [
    'bajas' => mysqli_affected_rows($com),
    'en_uso' => $en_uso,
]);
