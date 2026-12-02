<?php

declare(strict_types=1);

mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization, X-Auth-Token');

if (($_SERVER['REQUEST_METHOD'] ?? '') === 'OPTIONS') {
    http_response_code(204);
    exit;
}

$db = getenv('DB_NAME') ?: 'sistema_facturacion';
$host = getenv('DB_HOST') ?: 'localhost';
$port = (int) (getenv('DB_PORT') ?: 3306);
$user = getenv('DB_USER') ?: 'root';
$pw = getenv('DB_PASSWORD');
if ($pw === false) {
    $pw = '';
}

function responder(array $datos, int $codigo = 200): void
{
    http_response_code($codigo);
    echo json_encode($datos, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function exito(string $mensaje, array $extra = [], int $codigo = 200): void
{
    responder(array_merge(['ok' => true, 'mensaje' => $mensaje], $extra), $codigo);
}

function error_api(string $mensaje, int $codigo = 400): void
{
    responder(['ok' => false, 'error' => $mensaje], $codigo);
}

set_exception_handler(static function (Throwable $error): void {
    error_log($error->getMessage());

    if ($error instanceof mysqli_sql_exception) {
        $codigo = (int) $error->getCode();
        if ($codigo === 1062) {
            responder([
                'ok' => false,
                'error' => 'Ya existe un registro con esos datos.',
            ], 409);
        }
        if ($codigo === 1451) {
            responder([
                'ok' => false,
                'error' => 'No se puede eliminar: el registro está en uso.',
            ], 409);
        }
        if ($codigo === 1452) {
            responder([
                'ok' => false,
                'error' => 'El registro relacionado no existe.',
            ], 400);
        }
    }

    responder([
        'ok' => false,
        'error' => 'Ocurrió un error en la base de datos.',
    ], 500);
});

try {
    $com = mysqli_connect($host, $user, $pw, $db, $port);
    mysqli_set_charset($com, 'utf8mb4');
} catch (mysqli_sql_exception $error) {
    error_log($error->getMessage());
    responder([
        'ok' => false,
        'error' => 'No se pudo conectar con la base de datos.',
    ], 500);
}

function datos_entrada(): array
{
    $datos = array_merge($_GET, is_array($_POST) ? $_POST : []);

    $cuerpo = file_get_contents('php://input');
    if (is_string($cuerpo) && trim($cuerpo) !== '') {
        $json = json_decode($cuerpo, true);
        if (json_last_error() === JSON_ERROR_NONE && is_array($json)) {
            $datos = array_merge($datos, $json);
        } else {
            $formulario = [];
            parse_str($cuerpo, $formulario);
            if (is_array($formulario)) {
                $datos = array_merge($datos, $formulario);
            }
        }
    }

    $ruta = parse_url($_SERVER['REQUEST_URI'] ?? '', PHP_URL_PATH);
    $partes = array_values(array_filter(explode('/', (string) $ruta)));
    $ultimo = end($partes);
    if ($ultimo !== false && ctype_digit((string) $ultimo)
        && !array_key_exists('id', $datos)) {
        $datos['id'] = (int) $ultimo;
    }

    return $datos;
}

function texto(array $datos, string $clave, string $defecto = ''): string
{
    if (!array_key_exists($clave, $datos) || $datos[$clave] === null
        || is_array($datos[$clave])) {
        return $defecto;
    }
    return trim((string) $datos[$clave]);
}

function entero(array $datos, string $clave, ?int $defecto = null): ?int
{
    if (!array_key_exists($clave, $datos) || $datos[$clave] === ''
        || $datos[$clave] === null || is_array($datos[$clave])) {
        return $defecto;
    }
    if (!is_numeric($datos[$clave])) {
        return $defecto;
    }
    return (int) $datos[$clave];
}

function decimal(array $datos, string $clave, float $defecto = 0): float
{
    if (!array_key_exists($clave, $datos) || $datos[$clave] === ''
        || $datos[$clave] === null || is_array($datos[$clave])) {
        return $defecto;
    }
    $valor = str_replace(',', '.', (string) $datos[$clave]);
    return is_numeric($valor) ? (float) $valor : $defecto;
}

function booleano(array $datos, string $clave, int $defecto = 1): int
{
    if (!array_key_exists($clave, $datos) || $datos[$clave] === ''
        || $datos[$clave] === null) {
        return $defecto;
    }
    if (is_bool($datos[$clave])) {
        return $datos[$clave] ? 1 : 0;
    }
    return in_array(
        strtolower((string) $datos[$clave]),
        ['1', 'true', 'si', 'sí', 'yes', 'on'],
        true
    ) ? 1 : 0;
}

function entero_nulo(array $datos, string $clave): ?int
{
    $valor = entero($datos, $clave);
    return $valor !== null && $valor > 0 ? $valor : null;
}

function sql_entero_nulo(?int $valor): string
{
    return $valor === null ? 'NULL' : (string) $valor;
}

function escapar($com, string $valor): string
{
    return mysqli_real_escape_string($com, $valor);
}

function sql_texto_nulo($com, ?string $valor): string
{
    $valor = $valor === null ? '' : trim($valor);
    return $valor === '' ? 'NULL' : "'" . escapar($com, $valor) . "'";
}

const PBKDF2_ITERACIONES = 260000;
const PBKDF2_PREFIJO = 'pbkdf2_sha256$';
const SHA256_PREFIJO = 'sha256$';

function hashear_contrasenia(?string $texto): string
{
    $texto = trim((string) $texto);
    if ($texto === '') {
        return '';
    }

    $sal = bin2hex(random_bytes(16));
    $resumen = hash_pbkdf2(
        'sha256',
        $texto,
        (string) hex2bin($sal),
        PBKDF2_ITERACIONES,
        0
    );

    return PBKDF2_PREFIJO . PBKDF2_ITERACIONES . '$' . $sal . '$' . $resumen;
}

function verificar_contrasenia(?string $texto, ?string $almacenada): bool
{
    $texto = trim((string) $texto);
    $almacenada = (string) $almacenada;

    if ($texto === '' || $almacenada === '') {
        return false;
    }

    if (strpos($almacenada, PBKDF2_PREFIJO) === 0) {
        $partes = explode('$', $almacenada);
        if (count($partes) !== 4) {
            return false;
        }

        [, $iteraciones, $sal, $esperado] = $partes;
        $sal_binaria = @hex2bin($sal);
        if ($sal_binaria === false || (int) $iteraciones <= 0) {
            return false;
        }

        $calculado = hash_pbkdf2(
            'sha256',
            $texto,
            $sal_binaria,
            (int) $iteraciones,
            0
        );
        return hash_equals($esperado, $calculado);
    }

    if (strpos($almacenada, SHA256_PREFIJO) === 0) {
        return hash_equals(
            $almacenada,
            SHA256_PREFIJO . hash('sha256', $texto)
        );
    }

    $info = password_get_info($almacenada);
    if (($info['algoName'] ?? 'unknown') !== 'unknown') {
        return password_verify($texto, $almacenada);
    }

    // Compatibilidad con contraseñas antiguas en texto plano.
    return hash_equals($almacenada, $texto);
}

/* -------------------------------------------------------------------------
 * Sesión y permisos
 *
 * El token es un JSON firmado con HMAC-SHA256. No guarda estado en el
 * servidor, pero no puede ser modificado por el cliente: cualquier cambio
 * en el payload invalida la firma. Definí API_SECRET en el entorno de Apache en
 * producción (el valor por defecto es sólo para desarrollo local).
 * ---------------------------------------------------------------------- */

define('API_SECRET', getenv('API_SECRET') ?: 'facturacion-secret-local-cambiar-en-produccion');
const TOKEN_HORAS = 8;

function base64url_codificar(string $datos): string
{
    return rtrim(strtr(base64_encode($datos), '+/', '-_'), '=');
}

function base64url_decodificar(string $datos): string
{
    $relleno = strlen($datos) % 4;
    if ($relleno > 0) {
        $datos .= str_repeat('=', 4 - $relleno);
    }
    $resultado = base64_decode(strtr($datos, '-_', '+/'), true);
    return $resultado === false ? '' : $resultado;
}

function emitir_token(int $id_usuario, array $roles, string $rol): string
{
    $payload = [
        'uid' => $id_usuario,
        'roles' => array_values(array_unique($roles)),
        'rol' => $rol,
        'iat' => time(),
        'exp' => time() + TOKEN_HORAS * 3600,
    ];
    $json = json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    $firma = hash_hmac('sha256', $json, API_SECRET);
    return base64url_codificar($json) . '.' . base64url_codificar($firma);
}

function leer_token(): ?array
{
    $cabecera = $_SERVER['HTTP_AUTHORIZATION'] ?? '';
    $token = '';
    if (is_string($cabecera) && stripos($cabecera, 'Bearer ') === 0) {
        $token = trim(substr($cabecera, 7));
    }
    if ($token === '') {
        $alterna = $_SERVER['HTTP_X_AUTH_TOKEN'] ?? '';
        $token = is_string($alterna) ? trim($alterna) : '';
    }
    if ($token === '' || substr_count($token, '.') !== 1) {
        return null;
    }

    [$payload_codificado, $firma_codificada] = explode('.', $token, 2);
    $json = base64url_decodificar($payload_codificado);
    $firma = base64url_decodificar($firma_codificada);
    $esperada = hash_hmac('sha256', $json, API_SECRET);

    if ($firma === '' || !hash_equals($esperada, $firma)) {
        return null;
    }

    $payload = json_decode($json, true);
    if (!is_array($payload) || !isset($payload['exp']) || (int) $payload['exp'] < time()) {
        return null;
    }

    return $payload;
}

function normalizar_rol(array $roles): string
{
    foreach ($roles as $nombre) {
        $nombre = strtolower((string) $nombre);
        if (strpos($nombre, 'admin') !== false) {
            return 'admin';
        }
    }
    foreach ($roles as $nombre) {
        $nombre = strtolower((string) $nombre);
        if (strpos($nombre, 'gerente') !== false || strpos($nombre, 'supervisor') !== false) {
            return 'gerente';
        }
    }
    return 'empleado';
}

function usuario_autenticado(): array
{
    $payload = leer_token();
    if ($payload === null) {
        error_api('Sesión vencida o inválida. Ingresá nuevamente.', 401);
    }
    return $payload;
}

function registrar_historial(
    string $accion,
    string $entidad,
    ?int $id_registro,
    string $detalle
): void {
    global $com;
    $payload = leer_token();
    $id_usuario = $payload !== null && isset($payload['uid'])
        ? (int) $payload['uid']
        : null;
    $detalle = substr($detalle, 0, 255);

    mysqli_query(
        $com,
        "INSERT INTO historial_acciones
         (id_usuario, accion, entidad, id_registro, detalle)
         VALUES (" . sql_entero_nulo($id_usuario) . ", '"
            . escapar($com, $accion) . "', '"
            . escapar($com, $entidad) . "', "
            . sql_entero_nulo($id_registro) . ", '"
            . escapar($com, $detalle) . "')"
    );
}


function lista_escapada($com, array $valores): string
{
    $partes = [];
    foreach ($valores as $valor) {
        $partes[] = "'" . escapar($com, (string) $valor) . "'";
    }
    return implode(',', $partes);
}

function tabla_existe($com, string $tabla): bool
{
    $tabla_sql = escapar($com, $tabla);
    $res = mysqli_query($com, "SHOW TABLES LIKE '$tabla_sql'");
    return $res !== false && mysqli_num_rows($res) > 0;
}

function permiso_requerido(string $recurso, bool $lectura): string
{
    $mapa = [
        'usuario' => 'empleados',
        'rol' => 'roles',
        'usuario_rol' => 'roles',
        'estado' => 'estados',
        'estados' => 'estados',
        'proveedor' => 'proveedores',
        'producto' => 'productos',
        'producto_cantidad' => 'stock',
        'facturacion' => 'facturacion',
        'detalle_facturacion' => 'facturacion',
        'cliente' => 'clientes',
        'ventas' => 'ventas',
        'historial' => 'historial',
        'configuracion' => 'configuracion',
    ];
    $base = $mapa[$recurso] ?? $recurso;
    if ($base === 'ventas') {
        return 'ventas.ver';
    }
    return $base . ($lectura ? '.ver' : '.escribir');
}

function tiene_permiso_db($com, array $roles, string $clave): bool
{
    if ($roles === [] || !tabla_existe($com, 'rol_permiso')) {
        return false;
    }
    $clave_sql = escapar($com, $clave);
    $roles_sql = lista_escapada($com, $roles);
    $sql = "SELECT 1 FROM roles r
        INNER JOIN rol_permiso rp ON rp.id_rol = r.id
        INNER JOIN permiso p ON p.id = rp.id_permiso
        WHERE r.nombre IN ($roles_sql) AND p.clave = '$clave_sql'
        LIMIT 1";
    $res = mysqli_query($com, $sql);
    return $res !== false && mysqli_num_rows($res) > 0;
}

function permiso_db_sembrado($com, array $roles): bool
{
    // Si la tabla existe, el sistema decide por ella (falla cerrado cuando no
    // hay permisos para el rol). Si no existe, se usa la matriz embebida.
    return tabla_existe($com, 'rol_permiso');
}

function autorizar_endpoint(): void
{
    global $com;
    $ruta = parse_url($_SERVER['SCRIPT_NAME'] ?? '', PHP_URL_PATH);
    $ruta = str_replace('\\', '/', (string) $ruta);
    $partes = array_values(array_filter(explode('/', $ruta)));

    $indice = array_search('api', $partes, true);
    $recurso = '';
    if ($indice !== false && isset($partes[$indice + 1])) {
        $siguiente = $partes[$indice + 1];
        $recurso = strpos($siguiente, '.php') === false
            ? $siguiente
            : pathinfo($siguiente, PATHINFO_FILENAME);
    }
    $archivo = basename((string) $ruta);

    $publicos = ['login.php', 'registro.php', 'recuperar.php'];
    if (in_array($archivo, $publicos, true)) {
        return;
    }

    $payload = usuario_autenticado();
    $roles = $payload['roles'] ?? [];
    if (!is_array($roles)) {
        $roles = [];
    }
    $rol = normalizar_rol($roles);
    if ($rol === 'admin') {
        return;
    }

    $metodo = $_SERVER['REQUEST_METHOD'] ?? 'GET';
    $lectura = $metodo === 'GET';

    // Permisos granulares (tabla rol_permiso). Si el rol tiene permisos
    // sembrados, se decide por la tabla; si no, se usa la matriz embebida.
    $clave = permiso_requerido($recurso, $lectura);
    if ($clave !== '') {
        if (tiene_permiso_db($com, $roles, $clave)) {
            return;
        }
        if (permiso_db_sembrado($com, $roles)) {
            error_api('No tenés permisos para realizar esta acción.', 403);
        }
    }

    if ($rol === 'gerente') {
        $solo_admin = ['historial', 'configuracion'];
        $escritura_admin = ['usuario', 'rol', 'usuario_rol'];
        if (in_array($recurso, $solo_admin, true)
            || (!$lectura && in_array($recurso, $escritura_admin, true))) {
            error_api('No tenés permisos para realizar esta acción.', 403);
        }
        return;
    }

    $permitidos_empleado = ['cliente', 'facturacion', 'detalle_facturacion'];
    $solo_admin = ['historial', 'configuracion'];
    if (in_array($recurso, $solo_admin, true)
        || (!$lectura && !in_array($recurso, $permitidos_empleado, true))) {
        error_api('No tenés permisos para realizar esta acción.', 403);
    }
}


function paginar_resultado(array $filas, array $datos): ?array
{
    if (!array_key_exists('pagina', $datos)) {
        return null;
    }

    $pagina = entero($datos, 'pagina', 1);
    if ($pagina === null || $pagina < 1) {
        $pagina = 1;
    }

    $por_pagina = entero($datos, 'por_pagina', 10);
    if ($por_pagina === null || $por_pagina < 5 || $por_pagina > 50) {
        $por_pagina = 10;
    }

    $total = count($filas);
    $paginas = $total > 0 ? (int) ceil($total / $por_pagina) : 0;
    $desde = ($pagina - 1) * $por_pagina;

    return [
        'datos' => array_values(array_slice($filas, $desde, $por_pagina)),
        'total' => $total,
        'paginas' => $paginas,
        'pagina' => $pagina,
    ];
}

autorizar_endpoint();
