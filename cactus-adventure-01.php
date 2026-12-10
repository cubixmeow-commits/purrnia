<?php
// cactus-adventure-01, served fresh on every load.
// Mobile browsers cache the plain .html hard, so this wrapper sends
// no-store headers and streams the current cactus-adventure-01.html from disk.
// This is the link to bookmark and share.
declare(strict_types=1);

header('Content-Type: text/html; charset=UTF-8');
header('Cache-Control: no-store, no-cache, must-revalidate, max-age=0');
header('Pragma: no-cache');
header('Expires: 0');

$file = __DIR__ . '/cactus-adventure-01.html';
if (!is_file($file)) {
    http_response_code(503);
    echo 'This adventure is being rebuilt. Try again in a moment.';
    exit;
}
readfile($file);
