<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$usuario = texto($datos, 'usuario') ?: texto($datos, 'email');
$contrasenia = texto($datos, 'contrasenia');

if ($usuario === '' || $contrasenia === '') {
    error_api('Ingresá tu usuario y contraseña.', 400);
}

$usuario_sql = escapar($com, $usuario);
$resultado = mysqli_query(
    $com,
    "SELECT u.id, u.nombre, u.apellido, u.dni, u.habilitado,
            u.usuario, u.contrasena,
            c.id AS id_contacto
     FROM usuarios u
     LEFT JOIN usuarioxcontactos c ON c.id = u.id_contacto
     WHERE (u.usuario = '$usuario_sql' OR u.dni = '$usuario_sql')
     LIMIT 1"
);

$fila = mysqli_fetch_assoc($resultado);
if (!$fila) {
    error_api('Usuario o contraseña incorrectos.', 401);
}

if ((int) $fila['habilitado'] !== 1) {
    error_api('El usuario está deshabilitado.', 403);
}

if (!verificar_contrasenia($contrasenia, $fila['contrasena'] ?? '')) {
    error_api('Usuario o contraseña incorrectos.', 401);
}

$id_usuario = (int) $fila['id'];
$roles = [];
$roles_resultado = mysqli_query(
    $com,
    "SELECT r.nombre FROM roles r
     INNER JOIN usuxroles ur ON ur.id_rol = r.id
     WHERE ur.id_usuario = $id_usuario AND r.habilitado = 1
     ORDER BY r.id"
);
while ($rol = mysqli_fetch_assoc($roles_resultado)) {
    $roles[] = $rol['nombre'];
}

$permisos = [];

unset($fila['contrasena']);
$fila['id'] = $id_usuario;
$fila['habilitado'] = (int) $fila['habilitado'];
$fila['roles'] = $roles;
$fila['permisos'] = $permisos;
$fila['rol'] = normalizar_rol($roles);
$fila['email'] = $usuario;

exito('Sesión iniciada correctamente.', [
    'usuario' => $fila,
    'roles' => $roles,
    'rol' => $fila['rol'],
    'token' => emitir_token($id_usuario, $roles, $fila['rol']),
]);
