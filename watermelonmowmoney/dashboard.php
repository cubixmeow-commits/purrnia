<?php
// WatermelonMowMoney dashboard, served fresh on every load.
// Mobile browsers cache the plain .html hard, so this wrapper sends
// no-store headers and streams the current dashboard.html from disk.
// The build flow is unchanged: scripts/build_dashboard.py writes
// dashboard.html, the deployer syncs it, and this page always shows
// the latest build. This is the link to bookmark.
declare(strict_types=1);

header('Content-Type: text/html; charset=UTF-8');
header('Cache-Control: no-store, no-cache, must-revalidate, max-age=0');
header('Pragma: no-cache');
header('Expires: 0');

$file = __DIR__ . '/dashboard.html';
if (!is_file($file)) {
    http_response_code(503);
    echo 'Dashboard is being rebuilt. Try again in a moment.';
    exit;
}
readfile($file);
