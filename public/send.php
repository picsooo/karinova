<?php
header('Content-Type: application/json; charset=utf-8');
header('X-Robots-Tag: noindex');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); exit('{"ok":false}'); }
if (!empty($_POST['hp_field'])) { exit('{"ok":true}'); }
function f($k, $n = 300) { $v = isset($_POST[$k]) ? trim((string)$_POST[$k]) : ''; $v = str_replace(array("\r", "\n", "\0"), ' ', $v); return mb_substr($v, 0, $n, 'UTF-8'); }
$msg = isset($_POST['message']) ? mb_substr(trim((string)$_POST['message']), 0, 5000, 'UTF-8') : '';
$email = filter_var(f('email'), FILTER_VALIDATE_EMAIL);
if (!$email || f('company') === '' || f('name') === '' || f('phone') === '' || $msg === '' || empty($_POST['consent'])) { http_response_code(422); exit('{"ok":false}'); }
$body = "New enquiry from karinova.net (" . f('lang', 5) . ")\n\n"
  . "Company: " . f('company') . "\nWebsite: " . f('website') . "\nName: " . f('name') . "\nJob title: " . f('job')
  . "\nEmail: " . $email . "\nTelephone: " . f('phone') . "\nIndustry: " . f('industry') . "\nEnquiry type: " . f('enquiry')
  . "\n\nMessage:\n" . $msg . "\n";
$headers = "From: KARINOVA Website <no-reply@karinova.net>\r\nReply-To: " . $email . "\r\nBcc: wsaoudi@webminds.dz\r\nMIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit";
$subject = '=?UTF-8?B?' . base64_encode('Website enquiry - ' . f('company', 80)) . '?=';
$ok = @mail('contact@karinova.net', $subject, $body, $headers, '-fno-reply@karinova.net');
if (!$ok) { http_response_code(500); }
echo json_encode(array('ok' => (bool)$ok));
