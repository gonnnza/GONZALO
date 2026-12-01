<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$id = entero($datos, 'id');
if ($id === null || $id <= 0) {
    error_api('Falta el id de factura.');
}

mysqli_query($com, "UPDATE facturacion SET habilitado = 0 WHERE id = $id");
$bajas = mysqli_affected_rows($com);

// Las ventas se dan de baja, pero el stock no se repone (comportamiento
// del proyecto de referencia).
mysqli_query($com, "UPDATE ventas SET habilitado = 0 WHERE id_factura = $id");
registrar_historial('Eliminar', 'Factura', $id, 'Factura dada de baja.');

exito('Factura dada de baja correctamente.', [
    'bajas' => $bajas,
]);
