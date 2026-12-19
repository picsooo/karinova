<?php
header('Content-Type: application/json; charset=utf-8');
header('X-Robots-Tag: noindex');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); exit('{"ok":false}'); }
if (!empty($_POST['hp_field'])) { exit('{"ok":true}'); }
function f($k, $n = 300) { $v = isset($_POST[$k]) ? trim((string)$_POST[$k]) : ''; $v = str_replace(array("\r", "\n", "\0"), ' ', $v); return mb_substr($v, 0, $n, 'UTF-8'); }
function h($s) { return htmlspecialchars($s, ENT_QUOTES, 'UTF-8'); }
$msg = isset($_POST['message']) ? mb_substr(trim((string)$_POST['message']), 0, 5000, 'UTF-8') : '';
$email = filter_var(f('email'), FILTER_VALIDATE_EMAIL);
if (!$email || f('company') === '' || f('name') === '' || f('phone') === '' || $msg === '' || empty($_POST['consent'])) { http_response_code(422); exit('{"ok":false}'); }

$rows = array(
  'Société' => f('company'), 'Site web' => f('website'), 'Nom' => f('name'), 'Fonction' => f('job'),
  'E-mail' => $email, 'Téléphone' => f('phone'), 'Secteur' => f('industry'), 'Type de demande' => f('enquiry'),
  'Langue du site' => strtoupper(f('lang', 5))
);

$text = "Nouvelle demande depuis karinova.net\n\n";
foreach ($rows as $k => $v) { if ($v !== '') { $text .= $k . " : " . $v . "\n"; } }
$text .= "\nMessage :\n" . $msg . "\n";

$tr = '';
foreach ($rows as $k => $v) {
  if ($v === '') { continue; }
  $tr .= '<tr><td style="padding:11px 0;border-bottom:1px solid #EADFBF;font-family:Georgia,serif;font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#96700C;width:38%;vertical-align:top">' . h($k) . '</td>'
       . '<td style="padding:11px 0;border-bottom:1px solid #EADFBF;font-family:Arial,Helvetica,sans-serif;font-size:15px;color:#0A2C14;vertical-align:top">' . h($v) . '</td></tr>';
}
$html = '<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>'
 . '<body style="margin:0;padding:0;background:#F3ECD8">'
 . '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F3ECD8"><tr><td align="center" style="padding:28px 12px">'
 . '<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#FCF8EC;border:1px solid #C99A22">'
 . '<tr><td align="center" bgcolor="#0A2C14" style="background:#0A2C14;padding:34px 24px 28px;border-bottom:3px solid #C99A22">'
 . '<div style="font-family:Georgia,\'Times New Roman\',serif;font-size:30px;letter-spacing:9px;color:#FFFFFF">KARINOVA</div>'
 . '<div style="font-family:Georgia,serif;font-size:11px;letter-spacing:5px;color:#DDB445;padding-top:6px">BUSINESS SOLUTIONS</div></td></tr>'
 . '<tr><td style="padding:34px 34px 8px">'
 . '<div style="font-family:Georgia,serif;font-size:12px;letter-spacing:3px;text-transform:uppercase;color:#96700C">Formulaire de contact</div>'
 . '<div style="font-family:Georgia,\'Times New Roman\',serif;font-size:25px;line-height:1.3;color:#0A2C14;padding-top:8px">Nouvelle demande de ' . h(f('company')) . '</div>'
 . '<div style="width:60px;height:2px;background:#C99A22;margin-top:16px;font-size:0;line-height:0">&nbsp;</div></td></tr>'
 . '<tr><td style="padding:14px 34px 6px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">' . $tr . '</table></td></tr>'
 . '<tr><td style="padding:22px 34px 6px"><div style="font-family:Georgia,serif;font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#96700C;padding-bottom:10px">Message</div>'
 . '<div style="background:#FFFFFF;border-left:3px solid #C99A22;padding:18px 20px;font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.65;color:#24332D">' . nl2br(h($msg)) . '</div></td></tr>'
 . '<tr><td align="center" style="padding:28px 34px 36px"><a href="mailto:' . h($email) . '" style="display:inline-block;background:#C99A22;color:#0A2C14;font-family:Arial,Helvetica,sans-serif;font-size:12px;font-weight:bold;letter-spacing:3px;text-transform:uppercase;text-decoration:none;padding:15px 30px">Répondre à ' . h(f('name', 60)) . '</a></td></tr>'
 . '<tr><td align="center" bgcolor="#0A2C14" style="background:#0A2C14;padding:20px 24px;border-top:1px solid #C99A22">'
 . '<div style="font-family:Georgia,serif;font-style:italic;font-size:15px;color:#DDB445">Your Commercial Partner in Algeria</div>'
 . '<div style="font-family:Arial,Helvetica,sans-serif;font-size:11px;color:#B9C4BC;padding-top:6px">Message envoyé depuis le formulaire de karinova.net</div></td></tr>'
 . '</table></td></tr></table></body></html>';

$b = 'kn' . bin2hex(random_bytes(12));
$body = "--$b\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($text))
      . "--$b\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($html))
      . "--$b--\r\n";
$headers = "From: KARINOVA Website <no-reply@karinova.net>\r\nReply-To: " . $email . "\r\nMIME-Version: 1.0\r\nContent-Type: multipart/alternative; boundary=\"$b\"";
$subject = '=?UTF-8?B?' . base64_encode('Nouvelle demande - ' . f('company', 80)) . '?=';
$ok = @mail('contact@karinova.net', $subject, $body, $headers, '-fno-reply@karinova.net');
/* TEMP TEST: copie pour verification, a retirer */
@mail('wsaoudi@webminds.dz', $subject, $body, $headers, '-fno-reply@karinova.net');
if (!$ok) { http_response_code(500); }
echo json_encode(array('ok' => (bool)$ok));
