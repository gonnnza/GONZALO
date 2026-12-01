<?php
require_once __DIR__ . '/db.php';

$datos = datos_entrada();

$pagina = entero($datos, 'pagina', 1);
if ($pagina === null || $pagina < 1) {
    $pagina = 1;
}

$por_pagina = entero($datos, 'por_pagina', 10);
if ($por_pagina === null || $por_pagina < 5 || $por_pagina > 50) {
    $por_pagina = 10;
}

$busqueda = texto($datos, 'busqueda');

$where = '';
if ($busqueda !== '') {
    $busqueda_sql = escapar($com, $busqueda);
    $where = " WHERE CONCAT_WS(' ', COALESCE(u.nombre, ''), h.accion,
        h.entidad, h.detalle) LIKE '%$busqueda_sql%'";
}

$resultado = mysqli_query(
    $com,
    "SELECT COUNT(*) AS total
     FROM historial_acciones h
     LEFT JOIN usuarios u ON u.id = h.id_usuario" . $where
);
$fila_conteo = mysqli_fetch_assoc($resultado);
$total = (int) ($fila_conteo['total'] ?? 0);

$paginas = $total > 0 ? (int) ceil($total / $por_pagina) : 0;
$desde = ($pagina - 1) * $por_pagina;

$sql = "SELECT h.id, COALESCE(u.nombre, 'Sistema') AS usuario, h.accion,
        h.entidad, h.id_registro, h.detalle, h.fecha
    FROM historial_acciones h
    LEFT JOIN usuarios u ON u.id = h.id_usuario" . $where . "
    ORDER BY h.fecha DESC, h.id DESC
    LIMIT $por_pagina OFFSET $desde";

$resultado = mysqli_query($com, $sql);
$filas = [];
while ($fila = mysqli_fetch_assoc($resultado)) {
    $filas[] = $fila;
}

responder([
    'datos' => $filas,
    'total' => $total,
    'paginas' => $paginas,
    'pagina' => $pagina,
]);
