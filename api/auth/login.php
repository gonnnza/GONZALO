<?php
require_once __DIR__ . '/../db.php';

$datos = datos_entrada();
$email = strtolower(texto($datos, 'email'));
$contrasenia = texto($datos, 'contrasenia');

if ($email === '' || $contrasenia === '') {
    error_api('Ingresá tu correo y contraseña.', 400);
}

$email_sql = escapar($com, $email);
$resultado = mysqli_query(
    $com,
    "SELECT id, nombre, apellido, dni, telefono, email, direccion,
            habilitado, contrasenia
     FROM usuario
     WHERE email = '$email_sql'
     LIMIT 1"
);

$fila = mysqli_fetch_assoc($resultado);
if (!$fila) {
    error_api('Correo o contraseña incorrectos.', 401);
}

if ((int) $fila['habilitado'] !== 1) {
    error_api('El usuario está deshabilitado.', 403);
}

if (!verificar_contrasenia($contrasenia, $fila['contrasenia'] ?? '')) {
    error_api('Correo o contraseña incorrectos.', 401);
}

$id_usuario = (int) $fila['id'];
$roles = [];
$roles_resultado = mysqli_query(
    $com,
    "SELECT r.nombre FROM rol r
     INNER JOIN usuario_rol ur ON ur.id_rol = r.id
     WHERE ur.id_usuario = $id_usuario AND r.habilitado = 1
     ORDER BY r.id"
);
while ($rol = mysqli_fetch_assoc($roles_resultado)) {
    $roles[] = $rol['nombre'];
}

$permisos = [];
$permisos_resultado = false;
if (tabla_existe($com, 'permiso') && tabla_existe($com, 'rol_permiso')) {
    $permisos_resultado = mysqli_query(
        $com,
        "SELECT DISTINCT p.clave FROM permiso p
         INNER JOIN rol_permiso rp ON rp.id_permiso = p.id
         INNER JOIN rol r ON r.id = rp.id_rol AND r.habilitado = 1
         INNER JOIN usuario_rol ur ON ur.id_rol = r.id
         WHERE ur.id_usuario = $id_usuario
         ORDER BY p.clave"
    );
}
if ($permisos_resultado !== false) {
    while ($permiso = mysqli_fetch_assoc($permisos_resultado)) {
        $permisos[] = $permiso['clave'];
    }
}

unset($fila['contrasenia']);
$fila['id'] = $id_usuario;
$fila['habilitado'] = (int) $fila['habilitado'];
$fila['roles'] = $roles;
$fila['permisos'] = $permisos;
$fila['rol'] = normalizar_rol($roles);

exito('Sesión iniciada correctamente.', [
    'usuario' => $fila,
    'roles' => $roles,
    'rol' => $fila['rol'],
    'token' => emitir_token($id_usuario, $roles, $fila['rol']),
]);
