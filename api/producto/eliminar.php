<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de producto.');
}

// El producto puede figurar en facturas: con baja lógica no se bloquea,
// pero dejamos constancia en la respuesta y en el historial.
$usado = mysqli_query(
    $com,
    "SELECT 1 FROM detalle_facturacion WHERE id_producto = $id LIMIT 1"
);
$en_uso = mysqli_num_rows($usado) > 0;

mysqli_query($com, "UPDATE producto SET habilitado = 0 WHERE id = $id");
registrar_historial(
    'Eliminar',
    'Producto',
    $id,
    $en_uso
        ? 'Producto dado de baja (figuraba en facturas).'
        : 'Producto dado de baja.'
);

exito('Producto dado de baja correctamente.', [
    'bajas' => mysqli_affected_rows($com),
    'en_uso' => $en_uso,
]);
