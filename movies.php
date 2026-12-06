<?php
// Purrnia Movies: a private, key-gated movie shelf for iainreid.dev/purrnia.
// One page that lists every movie in the movies/ folder beside it, plays
// them in the browser (with range streaming, so full screen and seeking
// work, including on iPhone Safari), and accepts uploads into that folder.
// Unlinked: without the access key it answers like a missing page.
// The server stores only the SHA-256 hash of the key; the key itself lives
// in movies-key.txt beside the local repo, never in this file.

declare(strict_types=1);

const KEY_HASH = '506308a9d24e07c341d1c33c6c2c9bc65bb0802a0c4575f65260f42f47344a2f';
const MOVIES_DIR = __DIR__ . '/movies';
const COOKIE_NAME = 'purrnia_movies';
const TYPES = [
    'mp4'  => 'video/mp4',
    'm4v'  => 'video/mp4',
    'mov'  => 'video/quicktime',
    'webm' => 'video/webm',
    'mkv'  => 'video/x-matroska',
];

function not_found(): void
{
    http_response_code(404);
    header('Content-Type: text/plain; charset=utf-8');
    echo 'Not found.';
    exit;
}

function authed(): bool
{
    $k = (string)($_REQUEST['k'] ?? '');
    if ($k !== '' && hash_equals(KEY_HASH, hash('sha256', $k))) {
        setcookie(COOKIE_NAME, KEY_HASH, [
            'expires'  => time() + 60 * 60 * 24 * 180,
            'path'     => '/purrnia/',
            'httponly' => true,
            'samesite' => 'Lax',
        ]);
        return true;
    }
    $c = (string)($_COOKIE[COOKIE_NAME] ?? '');
    return $c !== '' && hash_equals(KEY_HASH, $c);
}

if (!authed()) {
    not_found();
}

function ensure_dir(): void
{
    if (!is_dir(MOVIES_DIR)) {
        mkdir(MOVIES_DIR, 0775, true);
    }
    $ht = MOVIES_DIR . '/.htaccess';
    if (!is_file($ht)) {
        @file_put_contents($ht, "Require all denied\nDeny from all\n");
    }
}

function clean_name(string $name): string
{
    $base = pathinfo($name, PATHINFO_FILENAME);
    $base = preg_replace('/[^A-Za-z0-9._-]+/', '-', (string)$base) ?? '';
    $base = trim($base, '-.');
    return $base === '' ? 'movie' : $base;
}

function movie_files(): array
{
    ensure_dir();
    $out = [];
    foreach (scandir(MOVIES_DIR) ?: [] as $f) {
        if ($f === '.' || $f === '..') {
            continue;
        }
        $ext = strtolower(pathinfo($f, PATHINFO_EXTENSION));
        if (!isset(TYPES[$ext])) {
            continue;
        }
        $path = MOVIES_DIR . '/' . $f;
        if (is_file($path)) {
            $out[] = ['name' => $f, 'size' => filesize($path), 'mtime' => filemtime($path)];
        }
    }
    usort($out, fn($a, $b) => $b['mtime'] <=> $a['mtime']);
    return $out;
}

function fmt_size(int $bytes): string
{
    if ($bytes >= 1073741824) {
        return number_format($bytes / 1073741824, 2) . ' GB';
    }
    if ($bytes >= 1048576) {
        return number_format($bytes / 1048576, 1) . ' MB';
    }
    if ($bytes >= 1024) {
        return number_format($bytes / 1024, 0) . ' KB';
    }
    return $bytes . ' B';
}

function ini_bytes(string $v): int
{
    $v = trim($v);
    if ($v === '') {
        return 0;
    }
    $n = (int)$v;
    switch (strtolower($v[strlen($v) - 1])) {
        case 'g': $n *= 1024; // fallthrough
        case 'm': $n *= 1024; // fallthrough
        case 'k': $n *= 1024;
    }
    return $n;
}

function upload_limit(): int
{
    $a = ini_bytes((string)ini_get('upload_max_filesize'));
    $b = ini_bytes((string)ini_get('post_max_size'));
    $lim = $a > 0 ? $a : PHP_INT_MAX;
    if ($b > 0) {
        $lim = min($lim, $b);
    }
    return $lim;
}

// --- streaming endpoint -------------------------------------------------------
if (isset($_GET['play'])) {
    ensure_dir();
    $name = basename((string)$_GET['play']);
    $ext = strtolower(pathinfo($name, PATHINFO_EXTENSION));
    if (!isset(TYPES[$ext])) {
        not_found();
    }
    $path = MOVIES_DIR . '/' . $name;
    if (!is_file($path)) {
        not_found();
    }
    $size = filesize($path);
    $start = 0;
    $end = $size - 1;
    $partial = false;
    $range = (string)($_SERVER['HTTP_RANGE'] ?? '');
    if ($range !== '' && preg_match('/bytes=(\d*)-(\d*)/', $range, $m)) {
        if ($m[1] === '' && $m[2] !== '') {
            $start = max(0, $size - (int)$m[2]);
        } else {
            $start = (int)$m[1];
            if ($m[2] !== '') {
                $end = min((int)$m[2], $size - 1);
            }
        }
        if ($start > $end || $start >= $size) {
            http_response_code(416);
            header('Content-Range: bytes */' . $size);
            exit;
        }
        $partial = true;
    }
    set_time_limit(0);
    if ($partial) {
        http_response_code(206);
        header('Content-Range: bytes ' . $start . '-' . $end . '/' . $size);
    }
    header('Content-Type: ' . TYPES[$ext]);
    header('Content-Length: ' . ($end - $start + 1));
    header('Accept-Ranges: bytes');
    header('Content-Disposition: inline; filename="' . str_replace('"', '', $name) . '"');
    $fh = fopen($path, 'rb');
    if ($fh === false) {
        not_found();
    }
    fseek($fh, $start);
    $remaining = $end - $start + 1;
    while ($remaining > 0 && !feof($fh)) {
        $chunk = fread($fh, (int)min(262144, $remaining));
        if ($chunk === false || $chunk === '') {
            break;
        }
        echo $chunk;
        flush();
        $remaining -= strlen($chunk);
    }
    fclose($fh);
    exit;
}

// --- actions (upload / delete) --------------------------------------------------
$notice = '';
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    ensure_dir();
    if (($_POST['action'] ?? '') === 'delete') {
        $name = basename((string)($_POST['file'] ?? ''));
        $ext = strtolower(pathinfo($name, PATHINFO_EXTENSION));
        $path = MOVIES_DIR . '/' . $name;
        if (isset(TYPES[$ext]) && is_file($path) && unlink($path)) {
            $notice = 'Removed ' . $name . '.';
        } else {
            $notice = 'That file could not be removed.';
        }
    } elseif (isset($_FILES['movie'])) {
        $f = $_FILES['movie'];
        $err = (int)($f['error'] ?? UPLOAD_ERR_NO_FILE);
        if ($err === UPLOAD_ERR_INI_SIZE || $err === UPLOAD_ERR_FORM_SIZE) {
            $notice = 'That file is bigger than the server upload limit (' . fmt_size(upload_limit()) . '). Nothing was saved.';
        } elseif ($err === UPLOAD_ERR_NO_FILE) {
            $notice = 'No file was chosen.';
        } elseif ($err !== UPLOAD_ERR_OK) {
            $notice = 'The upload did not finish. Nothing was saved.';
        } else {
            $ext = strtolower(pathinfo((string)$f['name'], PATHINFO_EXTENSION));
            if (!isset(TYPES[$ext])) {
                $notice = 'That kind of file cannot go on the shelf. Movies only: mp4, m4v, mov, webm, mkv.';
            } else {
                $base = clean_name((string)$f['name']);
                $name = $base . '.' . $ext;
                $i = 2;
                while (is_file(MOVIES_DIR . '/' . $name)) {
                    $name = $base . '-' . $i . '.' . $ext;
                    $i++;
                }
                if (move_uploaded_file((string)$f['tmp_name'], MOVIES_DIR . '/' . $name)) {
                    $notice = 'Added ' . $name . ' to the shelf.';
                } else {
                    $notice = 'The file could not be saved. Try again.';
                }
            }
        }
    }
}

// --- the shelf page ---------------------------------------------------------------
$movies = movie_files();
$limit = upload_limit();
$key = (string)($_REQUEST['k'] ?? '');

header('Content-Type: text/html; charset=utf-8');
header('X-Robots-Tag: noindex, nofollow');
?>
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Purrnia Movies</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Caveat:wght@500;600&family=DM+Sans:wght@300;400;500;600&family=Playfair+Display:wght@500;600&display=swap" rel="stylesheet">
<style>
  :root { --cream:#faf5ec; --cream-deep:#f3ead8; --warm-orange:#e8944a; --earth-brown:#8b6f4e;
          --text-warm:#5a4332; --text-muted:#9a8574; --card-bg:rgba(255,252,245,.85);
          --border-soft:rgba(180,150,110,.25); }
  * { box-sizing:border-box; }
  body { background:var(--cream); color:var(--text-warm); font-family:'DM Sans',sans-serif; margin:0; padding:34px 18px 60px; }
  .wrap { max-width:880px; margin:0 auto; }
  .eyebrow { font-family:'Caveat',cursive; font-size:1.5rem; color:var(--warm-orange); text-align:center; }
  h1 { font-family:'Playfair Display',serif; font-weight:600; font-size:2.6rem; text-align:center; margin:2px 0 4px; }
  .sub { text-align:center; color:var(--text-muted); font-weight:300; margin:0 0 26px; }
  .card { background:var(--card-bg); border:1px solid var(--border-soft); border-radius:20px; padding:22px; margin:0 0 22px;
          box-shadow:0 8px 24px rgba(139,111,78,.08); }
  .notice { border:1px dashed var(--warm-orange); border-radius:14px; padding:12px 16px; margin:0 0 22px; text-align:center; }
  form.upload { display:flex; flex-wrap:wrap; gap:12px; align-items:center; }
  form.upload input[type=file] { flex:1 1 260px; font:inherit; }
  button { background:var(--warm-orange); color:#fff; border:0; border-radius:10px; padding:11px 20px; font:inherit; cursor:pointer; }
  button.ghost { background:transparent; color:var(--earth-brown); border:1px solid var(--border-soft); padding:8px 14px; font-size:.9rem; }
  .hint { color:var(--text-muted); font-size:.88rem; font-weight:300; margin:10px 0 0; }
  .movie h2 { font-family:'Playfair Display',serif; font-size:1.3rem; font-weight:600; margin:0 0 4px; word-break:break-word; }
  .meta { color:var(--text-muted); font-size:.88rem; font-weight:300; margin:0 0 12px; }
  video { width:100%; border-radius:14px; background:#1d150e; display:block; }
  .row { display:flex; gap:10px; margin-top:12px; flex-wrap:wrap; }
  .empty { text-align:center; color:var(--text-muted); font-weight:300; padding:14px 0; }
  a { color:var(--earth-brown); }
</style>
</head>
<body>
<div class="wrap">
  <div class="eyebrow">the storytellers' own shelf</div>
  <h1>Purrnia Movies</h1>
  <p class="sub">Every movie in the folder, ready to watch. Tap the full screen button on any player to watch it big.</p>

  <?php if ($notice !== ''): ?>
    <p class="notice"><?= htmlspecialchars($notice, ENT_QUOTES, 'UTF-8') ?></p>
  <?php endif; ?>

  <div class="card">
    <form class="upload" method="post" enctype="multipart/form-data" action="">
      <?php if ($key !== ''): ?><input type="hidden" name="k" value="<?= htmlspecialchars($key, ENT_QUOTES, 'UTF-8') ?>"><?php endif; ?>
      <input type="file" name="movie" accept="video/*,.mkv" required>
      <button type="submit">Upload movie</button>
    </form>
    <p class="hint">Files up to <?= htmlspecialchars(fmt_size($limit), ENT_QUOTES, 'UTF-8') ?> each. Kinds that play in a browser: mp4, m4v, mov, webm (mkv is stored, but most browsers cannot play it).</p>
  </div>

  <?php if ($movies === []): ?>
    <div class="card"><p class="empty">The shelf is empty. Upload the first movie above.</p></div>
  <?php endif; ?>

  <?php foreach ($movies as $mv): ?>
    <div class="card movie">
      <h2><?= htmlspecialchars($mv['name'], ENT_QUOTES, 'UTF-8') ?></h2>
      <p class="meta"><?= htmlspecialchars(fmt_size((int)$mv['size']), ENT_QUOTES, 'UTF-8') ?> · added <?= htmlspecialchars(date('M j, Y, g:i a', (int)$mv['mtime']), ENT_QUOTES, 'UTF-8') ?></p>
      <video controls preload="metadata" playsinline src="?play=<?= urlencode($mv['name']) ?>"></video>
      <div class="row">
        <button type="button" class="ghost" onclick="var v=this.closest('.movie').querySelector('video'); if(v.requestFullscreen){v.requestFullscreen();} v.play();">Watch full screen</button>
        <form method="post" action="" onsubmit="return confirm('Remove this movie from the shelf for good?');">
          <?php if ($key !== ''): ?><input type="hidden" name="k" value="<?= htmlspecialchars($key, ENT_QUOTES, 'UTF-8') ?>"><?php endif; ?>
          <input type="hidden" name="action" value="delete">
          <input type="hidden" name="file" value="<?= htmlspecialchars($mv['name'], ENT_QUOTES, 'UTF-8') ?>">
          <button type="submit" class="ghost">Remove</button>
        </form>
      </div>
    </div>
  <?php endforeach; ?>

  <p class="sub"><a href="index.html">Back to Purrnia</a></p>
</div>
</body>
</html>
