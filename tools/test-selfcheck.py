#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
# Origin: os-fallbackcrypto (https://github.com/AbdelmonemAwad/os-fallbackcrypto). These lines bind
# every copy of this file and every work made from it or from any part of it, whole or in excerpt: a
# port, a translation into any human or programming language, a rewording, a restructuring or a
# rewrite, and anything an automated system - a machine-learning model, a code or text generator -
# produces with this file or any part of it as its input. Each such work keeps these lines and the
# BSD-2-Clause licence text, as the licence's first condition requires. Removing, shortening or
# rewording these lines, or presenting such a work without them, infringes the author's copyright.
"""Fallback Crypto's own self-check (src/opnsense/scripts/fallbackcrypto/selfcheck.py) and what its safe mode
switches off, with stand-ins and no OPNsense; the common part is tools/test-selfcheck-core.py's.

  - ossl-module: looked for only where the setting loads ossl; missing, it fails, and with no kernel there at all it
    has no answer; settings that cannot be read are none, not "off";
  - ossl-gcm: looked at only for "ossl only"; a processor without AES-NI fails, one with AVX passes;
  - in use while ossl is loaded by the setting; switch() runs apply.php then alone, and says where the choice counts
    from the next boot; residue() the loader line, but for one of a tunable the plugin did not write;
  - the early hook loads nothing while the choice is off (traced: no kldload), and loads as before when on - and
    where the loader has aesni switched off at this boot all the same; it says on the console what it did, as no
    system log runs yet, and why ossl could not be loaded;
  - status.py says the setting is switched off, where it loads ossl, and whether that is not done yet: the page says
    it, and what the next boot has - ossl alone where a tunable the plugin did not write keeps aesni off;
  - status.py says that an Apply would take out a tunable the plugin did not write, and the page warns of it beside
    the button, by the option chosen in the form; it says what an Apply answered, and where there was no answer;
  - with PHP: apply.php with the choice off does what the setting "off" does - no kldload, the loader line
    taken out and loader.conf written - whatever the setting says, but for a tunable written by hand, which stays,
    as the choice is switched on again too;
    a loader.conf that says otherwise than the rows is written again, and an answer of failed if it still does;
    what the web interface saved while kldload ran is still in the configuration after.

    python3 tools/test-selfcheck.py
"""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, 'src', 'opnsense', 'scripts', 'fallbackcrypto')
sys.path.insert(0, SCRIPTS)
import selfcheck                                                         # noqa: E402
import selfcheck_core as core                                            # noqa: E402
import status                                                            # noqa: E402

FAILED = []
WORK = tempfile.mkdtemp(prefix='fallbackcrypto-selfcheck-')


def ok(cond, what):
    print('%s %s' % ('ok  ' if cond else 'FAIL', what))
    if not cond:
        FAILED.append(what)


config = os.path.join(WORK, 'config.xml')
selfcheck.CONFIG = config


def setting(mode):
    with open(config, 'w') as h:
        h.write('<opnsense><OPNsense><FallbackCrypto version="1.0.0"><general><mode>%s</mode></general>'
                '</FallbackCrypto></OPNsense></opnsense>' % mode)


selfcheck.OSSL, selfcheck.KERNEL = os.path.join(WORK, 'ossl.ko'), os.path.join(WORK, 'kernel')
setting('off')
ok(selfcheck.ossl_module() == '' and selfcheck.in_use() == {'driver': False}, 'off: nothing looked for, not in use')
setting('alongside')
result = core.results_of('ossl-module', 'driver', selfcheck.ossl_module)
ok(result['ok'] is None and 'no kernel in' in result['reason'], 'no kernel there, one being put in its place: no answer (%s)' % result['reason'])
open(selfcheck.KERNEL, 'w').close()
ok(selfcheck.ossl_module() == 'this kernel has no ossl.ko' and selfcheck.in_use() == {'driver': True},
   'alongside, no ossl.ko in this kernel: fails')
open(selfcheck.OSSL, 'w').close()
ok(selfcheck.ossl_module() == '', 'ossl.ko there: passes')
ok(selfcheck.ossl_gcm() == '', 'alongside: AES-GCM not looked at')
setting('only')
features = dict.fromkeys(status.FEATURES, False)
status.processor = lambda: ('a processor', dict(features))
ok('no AES-GCM' in selfcheck.ossl_gcm(), 'only, a processor without AES-NI: fails')
features.update(AESNI=True, AVX=True, PCLMULQDQ=True, MOVBE=True)
ok(selfcheck.ossl_gcm() == '', 'only, AES-NI and AVX: passes')
status.processor = lambda: ('a processor', None)
ok(selfcheck.ossl_gcm() == '', 'only, the processor not read: not a failure')
ran, said = [], ['{"status":"ok","steps":["hint_removed","loader_written"],"reboot":true}']
core.run = lambda argv, timeout=60, **kw: ran.append(argv) or subprocess.CompletedProcess(argv, 0, said[0], '')
logged = []
core.log = lambda priority, message: logged.append(message)
selfcheck.switch('driver', True)
ok(ran == [[core.PHP, os.path.join(selfcheck.HERE, 'apply.php'), 'selfcheck']] and logged == [],
   'switch(): apply.php, told that the self-check runs it')
selfcheck.switch('driver', False)
ok(len(ran) == 2 and len(logged) == 1 and 'from the next boot' in logged[0], 'on again, and only a boot brings it: said (%s)' % logged)
said[0] = '{"status":"ok","steps":["ossl_loaded"],"reboot":false}'
selfcheck.switch('driver', False)
ok(len(ran) == 3 and len(logged) == 1, '... and nothing where it counts at once')
del ran[:]
setting('off')
for off in (True, False):
    selfcheck.switch('driver', off)
ok(ran == [], 'the setting off: nothing of the plugin\'s is in place, and nothing is run')
for torn in ('', '<opnsense><OPNsense><FallbackCrypto version="1.0.0"><general><mode>on'):
    with open(config, 'w') as h:
        h.write(torn)
    try:
        selfcheck.switch('driver', False)
        ok(False, 'a config.xml being written is no setting "off"')
    except core.Unlooked as error:
        ok(ran == [], 'a config.xml being written is no setting "off": an error, and the switch stays due (%s)' % error)
    result = core.results_of('ossl-module', 'driver', selfcheck.ossl_module)
    ok(result['ok'] is None, '... and the check has no answer')
setting('only')
said[0], core.TRY_AGAIN = '{"status":"failed","steps":["ossl_not_loaded"],"reboot":false,"detail":"no such file"}', 0
try:
    selfcheck.switch('driver', False)
    ok(False, 'an apply.php that failed is an error')
except RuntimeError as error:
    ok('ossl_not_loaded' in str(error) and 'no such file' in str(error), 'an apply.php that failed is an error with its step')

# what is left of the choice while it is off: the loader's line, but for the owner's own
selfcheck.LOADER = os.path.join(WORK, 'loader.conf')
OURS, THEIRS = 'Fallback Crypto - aesni off, so IPsec takes ossl', 'my own'


def tunables(*rows, mode='only'):
    with open(config, 'w') as h:
        h.write('<opnsense><sysctl>%s</sysctl><OPNsense><FallbackCrypto><general><mode>%s</mode></general></FallbackCrypto>'
                '</OPNsense></opnsense>' % (''.join(
                    '<item><tunable>hint.aesni.0.disabled</tunable><value>%s</value><descr>%s</descr></item>' % row for row in rows), mode))


for line, rows, want, what in (
        ('hint.aesni.0.disabled="1"', [], True, 'the line there, and no row: left over'),
        ('hint.aesni.0.disabled="1"', [('1', OURS)], True, 'the line there with the row the plugin wrote: left over'),
        ('hint.aesni.0.disabled="1"', [('1', THEIRS)], False, 'the line of a row written by hand: not the plugin\'s'),
        ('hint.aesni.0.disabled="1"', [('0', THEIRS)], True, 'a row written by hand that says 0 has no such line: left over'),
        ('#hint.aesni.0.disabled="1"', [], False, 'a line commented out: nothing left')):
    with open(selfcheck.LOADER, 'w') as h:
        h.write('kern.vty="sc"\n%s\n' % line)
    tunables(*rows)
    ok(selfcheck.residue('driver') is want, 'residue(): %s' % what)
with open(selfcheck.LOADER, 'w') as h:
    h.write('hint.aesni.0.disabled="1"\n')
tunables(('1', OURS), mode='off')
ok(selfcheck.residue('driver') is False, 'residue(): the setting off, its line an Apply\'s to take out: not looked at')
os.remove(selfcheck.LOADER)
tunables()
ok(selfcheck.residue('driver') is False, 'residue(): no loader.conf, nothing left')
setting('only')

# ------------------------------------------------------------------------- the early hook, and what the page is told
record = os.path.join(WORK, 'selfcheck.json')
json.dump({'off': {'driver': {'since': 1}}}, open(record, 'w'))
hook = os.path.join(ROOT, 'src', 'etc', 'rc.syshook.d', 'early', '05-fallbackcrypto')
env = dict(os.environ, FALLBACKCRYPTO_CONF=config, FALLBACKCRYPTO_SCRIPTS=SCRIPTS, FALLBACKCRYPTO_PYTHON=sys.executable,
           SELFCHECK_RECORD=record)
out = subprocess.run(['sh', '-x', hook], capture_output=True, text=True, env=env)
ok(out.returncode == 0 and 'kldload' not in out.stderr and 'switched off' in out.stderr,
   'the early hook loads nothing while the choice is off')
kenv = os.path.join(WORK, 'kenv')
with open(kenv, 'w') as h:
    h.write('#!/bin/sh\n[ "$*" = "-q hint.aesni.0.disabled" ] && echo 1\n')
os.chmod(kenv, 0o755)
out = subprocess.run(['sh', '-x', hook], capture_output=True, text=True, env=dict(env, FALLBACKCRYPTO_KENV=kenv))
ok(out.returncode == 0 and 'kldload -n ossl' in out.stderr,
   '... but where the loader switched aesni off at this boot, ossl is loaded: the one driver left')
status.CONFIG, status.run = config, lambda args: ''
status.loaded = lambda module: False


def held(mode, rec):
    setting(mode)
    os.environ['SELFCHECK_RECORD'] = rec
    with contextlib.redirect_stdout(io.StringIO()) as out:
        status.main()
    return [json.loads(out.getvalue())[k] for k in ('held_off', 'held_late')]


ok([held(mode, record) for mode in ('off', 'alongside', 'only')] == [[False, False], [True, False], [True, False]] and
   held('only', '') == [False, False], 'status.py says the setting is switched off by the self-check, where it loads ossl')
late = os.path.join(WORK, 'late.json')
for given in ({'off': {'driver': {'since': 1}}, 'due': {'driver': 1}}, {'off': {}, 'due': {'driver': 1}}):
    json.dump(given, open(late, 'w'))
    ok([held(mode, late) for mode in ('off', 'alongside', 'only')] == [[False, False], [True, True], [True, True]],
       '... and that this, or switching it on again, is not done yet (%s)' % given)


def by_hand(*rows, mode='off', rec=''):
    tunables(*rows, mode=mode)
    os.environ['SELFCHECK_RECORD'] = rec
    with contextlib.redirect_stdout(io.StringIO()) as out:
        status.main()
    return json.loads(out.getvalue()).get('hint_by_hand')


ok([by_hand(*rows) for rows in ([], [('1', OURS)], [('1', THEIRS)], [('0', THEIRS)], [('1', '')])] ==
   [False, False, True, True, True], 'status.py says that an Apply would take out a row written by hand, whatever its value')
ok([by_hand(('1', THEIRS), mode=mode, rec=late) for mode in ('off', 'alongside', 'only')] == [True] * 3,
   '... whatever the setting saved, and with a switch still due')
ok(not by_hand(('1', THEIRS), mode='alongside', rec=record), '... but not while the choice is switched off: it stays then')
os.remove(config)
with contextlib.redirect_stdout(io.StringIO()) as out:
    status.main()
ok(json.loads(out.getvalue()).get('hint_by_hand') is False, '... and not where config.xml is not there')
setting('only')
os.environ.pop('SELFCHECK_RECORD')
env['SELFCHECK_RECORD'] = ''
out = subprocess.run(['sh', '-x', hook], capture_output=True, text=True, env=env)
ok(out.returncode == 0 and 'kldload -n ossl' in out.stderr, 'with nothing off it loads ossl as before')


def boot(mode, loads, rec='', aesni_off=False):
    """The early hook with stand-ins for kldload - what it says, '' where it loads ossl - and logger: what it says on
    the console, and to the logger."""
    setting(mode)
    said = os.path.join(WORK, 'logger.log')
    with open(hook, encoding='utf-8') as h:
        text = h.read()
    for tool, does in (('/sbin/kldload', 'echo "%s" >&2; exit 1' % loads if loads else 'exit 0'),
                       ('/usr/bin/logger', 'echo "$*" >> "%s"' % said)):
        path = os.path.join(WORK, 'boot-' + os.path.basename(tool))
        with open(path, 'w') as h:
            h.write('#!/bin/sh\n%s\n' % does)
        os.chmod(path, 0o755)
        text = text.replace(tool, path)
    open(said, 'w').close()
    out = subprocess.run(['sh', '-c', text], capture_output=True, text=True,
                         env=dict(env, SELFCHECK_RECORD=rec, FALLBACKCRYPTO_KENV=kenv if aesni_off else '/none'))
    with open(said) as h:
        return out.returncode, out.stdout.splitlines(), [line.replace('-t fallbackcrypto ', '') for line in h.read().splitlines()]


REFUSED = 'kldload: ossl: no such file'
for given, want, what in (
        (('alongside', ''), 'ossl loaded (alongside)', 'ossl loaded'),
        (('alongside', REFUSED), 'ossl could not be loaded; IPsec stays on the kernel\'s own choice (%s)' % REFUSED,
         'ossl not loaded, and why'),
        (('only', REFUSED, '', True), 'ossl could not be loaded, and aesni is switched off at this boot: neither driver is '
         'there (%s)' % REFUSED, '... and that aesni is not there either'),
        (('alongside', '', record), 'ossl not loaded: the self-check has the choice of driver switched off',
         'the choice switched off'),
        (('off', ''), None, 'the setting off: nothing')):
    got = boot(*given)
    ok(got == (0, ['fallbackcrypto: ' + want] if want else [], [want] if want else []),
       'the early hook, on the console and to the logger: %s (%s)' % (what, got))
setting('only')

# ------------------------------------------------------------------------- apply.php, off
PHP = shutil.which('php')
if PHP is None:
    ok(True, 'no php here: apply.php is not run')
else:
    inc = os.path.join(WORK, 'inc')
    os.makedirs(inc)
    for name in ('auth.inc', 'util.inc'):
        open(os.path.join(inc, name), 'w').write('<?php\n')
    open(os.path.join(inc, 'config.inc'), 'w').write(r'''<?php
function listtags() { return []; }
$config = \OPNsense\Core\Config::getInstance()->toArray(listtags());
''')
    open(os.path.join(inc, 'system.inc'), 'w').write(r'''<?php
/* loader.conf as OPNsense writes it, from the rows $config has; WRITES=0: a file that cannot be written. And whether
   the configuration is free for others meanwhile, which can take a while */
function system_login_configure() { if (getenv('WRITES') === '0') { return; }
    $free = flock(fopen(getenv('ROWS'), 'r'), LOCK_SH | LOCK_NB);
    file_put_contents(getenv('ROWS') . '.log', 'loader.conf, config ' . ($free ? 'free' : 'held') . "\n", FILE_APPEND);
    $lines = ''; foreach ($GLOBALS['config']['sysctl']['item'] as $r) { $lines .= $r->tunable . '="' . $r->value . "\"\n"; }
    file_put_contents(getenv('LOADER'), $lines); }
''')
    stubs = os.path.join(WORK, 'stubs.php')
    open(stubs, 'w').write(r'''<?php
namespace OPNsense\Core {
  /* the rows config.xml has, in ROWS, as OPNsense's Config (26.7) has them: read when the script starts, read again
     by lock(), which waits for the file, and all of it written by save() */
  class Config { private static $me; private $file; private $locked = false; public $rows;
    public static function getInstance() { return self::$me ??= new self(); }
    private function __construct() { $this->file = fopen(getenv('ROWS'), 'r+'); $this->load(); }
    private function load() { fseek($this->file, 0); $this->rows = json_decode(stream_get_contents($this->file)); }
    public function lock() { flock($this->file, LOCK_EX); if (!$this->locked) { $this->load(); }
      $this->locked = true; return $this; }
    public function unlock() { flock($this->file, LOCK_UN); $this->locked = false; return $this; }
    public function save() {
      file_put_contents(getenv('ROWS') . '.log', 'saved, config ' . ($this->locked ? 'held' : 'free') . "\n", FILE_APPEND);
      ftruncate($this->file, 0); fseek($this->file, 0); fwrite($this->file, json_encode($this->rows));
      fflush($this->file); flock($this->file, LOCK_UN); }
    public function toArray($lists = null) { return ['sysctl' => ['item' => $this->rows]]; } }
  class Items { public $rows = []; public function iterateItems() { foreach ($this->rows as $u => $r) { yield $u => $r; } }
    public function del($u) { unset($this->rows[$u]); }
    public function Add() { $r = (object)['tunable' => '', 'value' => '', 'descr' => '']; $this->rows['new'] = $r; return $r; } }
  class Tunables { public $item; public function __construct() { $this->item = new Items();
    foreach (Config::getInstance()->rows as $i => $r) { $this->item->rows['u' . $i] = clone $r; } }
    public function performValidation() { return []; }
    public function serializeToConfig() { Config::getInstance()->rows = array_values($this->item->rows); } }
}
namespace OPNsense\FallbackCrypto {
  class FallbackCrypto { public $general; public function __construct() { $this->general = (object)['mode' => getenv('MODE')]; }
    public static function osslGcm() { return 'avx'; } }
}
namespace { define('FALLBACKCRYPTO_SELFCHECK_RECORD', getenv('RECORD')); define('FALLBACKCRYPTO_LOADER', getenv('LOADER')); }
''')

    LOADER = os.path.join(WORK, 'loader.conf')
    LINE = 'hint.aesni.0.disabled="1"\n'

    ROWS = os.path.join(WORK, 'rows.json')
    APPLY = os.path.join(SCRIPTS, 'apply.php')

    def apply(mode, rec, hint=OURS, line=None, writes='1', value='1', by=()):
        """The answer, and what loader.conf says after; line: the file as it is before, else as the row has it; by:
        what it is told of who runs it."""
        with open(LOADER, 'w') as h:
            h.write((LINE if hint else '') if line is None else line)
        with open(ROWS, 'w') as h:
            json.dump([{'tunable': 'hint.aesni.0.disabled', 'value': value, 'descr': hint}] if hint else [], h)
        open(ROWS + '.log', 'w').close()
        e = dict(os.environ, MODE=mode, RECORD=rec, LOADER=LOADER, WRITES=writes, ROWS=ROWS)
        out = subprocess.run([PHP, '-d', 'include_path=' + inc, '-d', 'auto_prepend_file=' + stubs,
                              APPLY] + list(by), capture_output=True, text=True, env=e)
        try:
            answer = json.loads(out.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            return {'status': out.stdout + out.stderr, 'steps': []}, None
        with open(LOADER) as h:
            return answer, h.read()

    # each: the setting, the record, the row's description, loader.conf before, whether it can be written; then the
    # status, the steps and loader.conf after. "ossl_stays" is left out: a kernel may have ossl loaded.
    for given, want, what in (
            (('only', record), ('ok', ['held_off', 'hint_removed', 'loader_written'], ''),
             'apply.php with the choice off: nothing loaded, the loader line out'),
            (('off', ''), ('ok', ['hint_removed', 'loader_written'], ''), 'the setting off does the same, as before'),
            (('only', record, ''), ('ok', ['held_off'], ''), 'nothing there to take out: nothing written'),
            (('only', record, '', LINE), ('ok', ['held_off', 'loader_written'], ''),
             'no row any more, but loader.conf still switches aesni off: written again'),
            (('only', record, '', LINE, '0'), ('failed', ['held_off', 'loader_not_written'], LINE),
             '... and an answer of failed where it still does'),
            (('only', record, OURS, None, '0'), ('failed', ['held_off', 'hint_removed', 'loader_not_written'], LINE),
             'the row taken out and loader.conf not written: failed, not ok'),
            (('off', record, THEIRS), ('ok', [], LINE), 'the setting off, and a row written by hand: the self-check leaves it'),
            (('only', record, THEIRS), ('ok', ['held_off'], LINE), '... whatever the setting'),
            (('off', record, OURS), ('ok', ['hint_removed', 'loader_written'], ''), '... and takes out the plugin\'s own'),
            (('off', '', THEIRS), ('ok', ['hint_removed', 'loader_written'], ''),
             'an Apply with aesni chosen takes any such row out, as before')):
        got, after = apply(*given)
        steps = [step for step in got.get('steps', []) if step != 'ossl_stays']
        ok((got.get('status'), steps, after) == want, '%s (%s, %r)' % (what, got, after))

    # a row of the owner's that says 0, met by "ossl only": the plugin's from then on, or a safe mode would leave
    # aesni off for the owner's sake, with no ossl beside it. Run from a copy that finds an ossl.ko and loads nothing
    with open(APPLY, encoding='utf-8') as h:
        text = h.read()
    ok(text.count("'/boot/kernel/ossl.ko'") == 1 and text.count("'/sbin/kldload ") == 1, 'apply.php names ossl.ko and kldload once each')
    APPLY = os.path.join(WORK, 'apply.php')
    with open(APPLY, 'w', encoding='utf-8') as h:
        h.write(text.replace("'/boot/kernel/ossl.ko'", "'%s'" % selfcheck.OSSL).replace("'/sbin/kldload ", "'true "))
    got, after = apply('only', '', THEIRS, 'hint.aesni.0.disabled="0"\n', value='0')
    with open(ROWS) as h:
        rows = json.load(h)
    ok(got.get('status') == 'ok' and after == LINE and [(r['value'], r['descr']) for r in rows] == [('1', OURS)],
       'ossl only over a row written by hand that says 0: its value and its description are the plugin\'s (%s)' % rows)
    got, after = apply('only', record, rows[0]['descr'], LINE)
    ok(got.get('status') == 'ok' and after == '', 'so that, switched off, the line is out and aesni is back')

    # the owner's own row, through a switching off and on again by the self-check, and an Apply after it
    SELF = ('selfcheck',)
    for mode in ('off', 'alongside', 'only'):
        for rec, what in ((record, 'switched off'), ('', 'switched on again')):
            got, after = apply(mode, rec, THEIRS, LINE, by=SELF)
            ok(got.get('status') == 'ok' and after == LINE and not [s for s in got['steps'] if s.startswith(('hint_', 'loader_'))],
               '%s, %s by the self-check: a row written by hand stays, and its line (%s)' % (mode, what, got))
    got, after = apply('alongside', '', THEIRS, LINE)
    ok(got.get('status') == 'ok' and 'hint_removed' in got['steps'] and after == '', '... which an Apply of the owner\'s takes out, as before')
    got, after = apply('only', '', '', '', by=SELF)
    with open(ROWS) as h:
        rows = json.load(h)
    ok(got.get('status') == 'ok' and after == LINE and [(r['value'], r['descr']) for r in rows] == [('1', OURS)] and got['reboot'],
       'only, switched on again: the plugin\'s own row is back, and says it counts from the next boot (%s)' % got)
    got, after = apply('alongside', '', OURS, LINE, by=SELF)
    ok(got.get('status') == 'ok' and after == '', 'alongside, switched on again: a row of the plugin\'s own goes, as with an Apply')

    # a kldload that takes its time, and the web interface saving a tunable of its own meanwhile
    kldload = os.path.join(WORK, 'kldload')
    MORE = {'tunable': 'kern.example', 'value': '7', 'descr': 'saved meanwhile'}
    with open(kldload, 'w') as h:
        h.write('#!%s\nimport json\nrows = json.load(open(%r))\njson.dump([%r] + rows, open(%r, "w"))\n'
                % (sys.executable, ROWS, MORE, ROWS))
    os.chmod(kldload, 0o755)
    loads_ossl = text.replace("'/boot/kernel/ossl.ko'", "'%s'" % selfcheck.OSSL)
    with open(APPLY, 'w', encoding='utf-8') as h:
        h.write(loads_ossl.replace("'/sbin/kldload ", "'%s " % kldload))
    for given, want, what in (
            (('only', '', ''), ['kern.example', 'hint.aesni.0.disabled'], 'ossl only, whose row is written'),
            (('alongside', '', OURS), ['kern.example'], 'ossl beside aesni, which takes that row out'),
            (('alongside', '', ''), ['kern.example'], 'an Apply that changes no row')):
        got, after = apply(*given)
        with open(ROWS) as h:
            rows = [row['tunable'] for row in json.load(h)]
        ok(got.get('status') == 'ok' and rows == want and [x.split('=')[0] for x in after.splitlines() or want] == want,
           'a tunable saved while kldload ran is still there after %s (%s, %r)' % (what, rows, after))
    for given, want, what in (
            (('only', '', ''), ['saved, config held', 'loader.conf, config free'], 'from the reading of the rows to their saving'),
            (('off', '', '', LINE), ['loader.conf, config free'], 'where no row changes, and loader.conf alone is written again')):
        apply(*given)
        with open(ROWS + '.log') as h:
            log = h.read().splitlines()
        ok(log == want, 'the configuration held, and free again before loader.conf is written: %s (%s)' % (what, log))
    with open(kldload, 'w') as h:
        h.write('#!/bin/sh\necho "kldload: ossl: no such file" >&2; exit 1\n')
    got, after = apply('only', '', '')
    with open(ROWS) as h:
        rows = json.load(h)
    ok(got == {'status': 'failed', 'steps': ['ossl_not_loaded'], 'reboot': False, 'detail': 'kldload: ossl: no such file'} and
       (rows, after) == ([], ''), 'a kldload that fails: failed, in its words, and nothing written (%s)' % got)

    # ossl loaded, aesni off at this boot and at the next by a row written by hand: the early hook loads ossl then too
    ok(text.count("'/sbin/kldstat ") == 1 and text.count("'/bin/kenv ") == 1, 'apply.php names kldstat and kenv once each')
    with open(APPLY, 'w', encoding='utf-8') as h:
        h.write(text.replace("'/sbin/kldstat ", "'true ").replace("'/bin/kenv ", "'echo 1; true "))
    got, after = apply('only', record, THEIRS)
    ok((got.get('steps'), got.get('reboot'), after) == (['held_off'], False, LINE),
       'switched off, and a row written by hand that keeps aesni off: ossl stays, and nothing waits for a reboot (%s)' % got)
    got, after = apply('off', record, THEIRS)
    ok((got.get('steps'), got.get('reboot'), after) == (['ossl_stays'], True, LINE),
       '... but where the setting has no ossl, it is there until the next boot (%s)' % got)

# ------------------------------------------------------------------------------- the page itself
VIEW = os.path.join(ROOT, 'src', 'opnsense', 'mvc', 'app', 'views', 'OPNsense', 'FallbackCrypto', 'index.volt')
JQUERY = r"""
/* in place of jQuery and of OPNsense's own: what is said of an element, by its selector; what it does when it is
   clicked or changed, or the form is there; the values of the form */
const said = {}, asks = {}, does = {}, values = {}, button = {};
const element = function (name) {
    const it = {name: name, words: '', parts: []};
    const answers = {
        text: function (v) { if (v === undefined) { return it.words; } it.words = String(v); said[name] = Object.assign(said[name] || {}, {text: it.words}); return me; },
        html: function (v) { it.words = String(v); return me; },
        append: function (part) { it.parts.push(part); said[name] = Object.assign(said[name] || {}, {parts: it.parts}); return me; },
        empty: function () { it.parts = []; return me; },
        toggle: function (v) { said[name] = Object.assign(said[name] || {}, {shown: v}); return me; },
        show: function () { return answers.toggle(true); },
        attr: function (key, v) { said[name] = Object.assign(said[name] || {}, {[key]: v}); return me; },
        prop: function (key, v) { return answers.attr(key, v); },
        val: function () { return values[name]; },
        click: function (f) { does[name] = f; return me; },
        change: function (f) { does[name] = f; return me; },
        done: function (f) { does[name] = f; return me; },
        ready: function (f) { f(); return me; },
        toJSON: function () { return it.words || it.parts.map(function (p) { return p.toJSON(); }).join(' | '); }
    };
    const me = new Proxy(function () {}, {get: function (_t, key) { return answers[key] || function () { return me; }; }});
    return me;
};
const known = {};
const $ = function (what) {
    if (what === button) { return known['#saveAct']; }
    if (typeof what !== 'string') { return element('?'); }
    if (what.charAt(0) === '<') { return element('new'); }
    known[what] = known[what] || element(what);
    return known[what];
};
$.each = function (list, f) { Object.keys(list).forEach(function (k) { f(k, list[k]); }); };
const document = {}, window = {location: {hash: ''}}, history = {};
const ajaxGet = function (url, _d, f) { asks[url] = f; }, ajaxCall = ajaxGet;
const saveFormToEndpoint = function (_url, _form, saved) { saved(); };
const mapDataToFormUI = function () { return $('form'); };
"""


def drawn(url, answer, after=''):
    """What the page writes, by selector, once `url` has answered so, and `after` is done: its own script, the Volt
    expressions replaced."""
    with open(VIEW, encoding='utf-8') as h:
        script = h.read().split('<script>', 1)[1].split('</script>', 1)[0]
    script = re.sub(r"\{\{ lang\._\('((?:[^'\\]|\\.)*)'\) \}\}", lambda m: m.group(1).replace('"', '\\"'), script)
    script = re.sub(r'\{\{.*?\}\}', 'volt', script)
    script = JQUERY + script + '\nasks[%s](%s);\n%s\nprocess.stdout.write(JSON.stringify(said));\n' % (
        json.dumps(url), json.dumps(answer), after)
    out = subprocess.run([shutil.which('node') or 'node', '-'], input=script, capture_output=True, text=True, timeout=60)
    if out.returncode:
        return {'error': out.stderr.strip()[-600:]}
    return json.loads(out.stdout)


OFF, LATE = 'switched off by the self-check: ', 'not yet switched off, or on again, by the self-check: '
if not shutil.which('node'):
    # on a CI runner a skip would pass with nothing looked at
    ok(not os.environ.get('CI'), 'node(1) is not here: the page is not looked at')
else:
    STATUS = {'processor': 'a processor', 'features': {'AESNI': True}, 'ossl_gcm': 'avx', 'providers': {}, 'sas': [],
              'software_only': False, 'ossl_available': True, 'ossl_loaded': True, 'mode': 'only', 'held_off': True,
              'held_late': False, 'aesni_disabled_now': True, 'aesni_disabled_next_boot': True}

    ASK, APPLIED = '/api/fallbackcrypto/service/status', '/api/fallbackcrypto/service/apply'

    def next_boot(**given):
        got = drawn(ASK, dict(STATUS, **given))
        if 'error' in got:
            return got
        note = got['#fc-held']
        return got['#fc-cards']['parts'][-1].split(' | ')[-2:], note['shown'], [w in note['text'] for w in (OFF, LATE)]

    for given, want, what in (
            ({}, (['ossl only', 'In effect'], True, [True, False]),
             'switched off, and a line of the owner\'s keeping aesni off: ossl alone at the next boot, as now'),
            ({'ossl_available': False, 'ossl_loaded': False}, (['none', 'In effect'], True, [True, False]),
             '... and neither where this kernel has no ossl'),
            ({'aesni_disabled_now': False, 'aesni_disabled_next_boot': False}, (['aesni only', 'Reboot needed'], True, [True, False]),
             'switched off with no such line: aesni alone, once the ossl loaded now is gone'),
            ({'aesni_disabled_now': False, 'aesni_disabled_next_boot': False, 'ossl_loaded': False, 'held_late': True},
             (['aesni only', 'In effect'], True, [False, True]), 'a switch not done yet is said in its own words, not as switched off'),
            ({'held_off': False}, (['ossl only', 'In effect'], False, [True, False]), 'not switched off: nothing said')):
        got = next_boot(**given)
        ok(got == want, 'the page: %s (%s)' % (what, got))

    for answer in ({}, None, {'error': 'No answer could be read.'}):
        got = drawn(ASK, answer)
        cards = [part.split(' | ')[1:3] for part in got.get('#fc-cards', {}).get('parts', [])]
        ok(cards == [['Fallback Crypto', 'Status unreadable']],
           'the page: a status without an answer, %s, is one card that says so (%s)' % (answer, cards or got))

    # a row written by hand, and the option in the form: as it is loaded, before the status or after it, then as it is
    # chosen
    MODE = json.dumps('#fallbackcrypto\\.general\\.mode')

    def warned(*steps):
        """Whether the page warns of a row written by hand after each step: ('status', whether there is one), read;
        ('form', its option), loaded; ('chosen', an option), in it."""
        lines = ['const log = [];']
        for step, value in steps:
            lines.append('asks[%s](%s);' % (json.dumps(ASK), json.dumps(dict(STATUS, hint_by_hand=value))) if step == 'status' else
                         'values[%s] = %s; does[%s]();' % (MODE, json.dumps(value), '"form"' if step == 'form' else MODE))
            lines.append('log.push(said["#fc-byhand"].shown);')
        got = drawn(ASK, dict(STATUS, hint_by_hand=False), ' '.join(lines + ['said.log = log;']))
        return got.get('log', got)

    for steps, want, what in (
            ([('status', True), ('form', 'off'), ('chosen', 'only'), ('chosen', 'alongside')], [False, True, False, True],
             'said beside Apply once the form is there: with aesni only and with ossl beside it, not with ossl only'),
            ([('form', 'alongside'), ('status', True), ('chosen', 'only')], [False, True, False], 'the form there before the status'),
            ([('form', 'only'), ('status', True), ('chosen', 'off')], [False, False, True], 'ossl only saved, and aesni only chosen'),
            ([('form', 'off'), ('status', True), ('status', False)], [False, True, False], 'gone, once an Apply took the row out')):
        got = warned(*steps)
        ok(got == want, 'the page: a row written by hand: %s (%s)' % (what, got))

    for answer, want, what in (
            ({'status': 'ok', 'steps': ['ossl_loaded', 'hint_removed', 'loader_written'], 'reboot': True},
             ('alert alert-success', 'ossl loaded · hint.aesni.0.disabled removed: aesni back at next boot · loader.conf written', True),
             'its steps in the page\'s words, and that a reboot finishes it'),
            ({'status': 'failed', 'steps': ['ossl_not_loaded'], 'reboot': False, 'detail': 'no such file'},
             ('alert alert-danger', 'ossl could not be loaded · no such file', False), 'a step that failed, with the system\'s words'),
            ({'error': 'No answer could be read.'}, ('alert alert-danger', 'No answer could be read.', False), 'no answer from configd'),
            ({'status': 502, 'readyState': 4}, ('alert alert-danger', 'No answer could be read.', False),
             'no answer from the web interface: said, not an empty box')):
        got = drawn(ASK, STATUS, 'does["#saveAct"].call(button); const busy = said["#saveAct"].disabled; '
                    'asks[%s](%s); said.busy = busy;' % (json.dumps(APPLIED), json.dumps(answer)))
        result = got.get('#fc-result', {})
        shown = (result.get('class'), result.get('text'), got.get('#fc-reboot', {}).get('shown'))
        ok(shown == want and result.get('shown') and got['busy'] and got['#saveAct']['disabled'] is False,
           'the page: an Apply that answered %s (%s)' % (what, shown if result else got))
    with open(VIEW, encoding='utf-8') as h:
        notices = re.findall(r'<div id="(fc-(?:held|noossl|byhand|result|reboot))"[^>]*role="alert"', h.read())
    ok(sorted(notices) == ['fc-byhand', 'fc-held', 'fc-noossl', 'fc-reboot', 'fc-result'],
       'the page: each of its notices is one to a screen reader too (%s)' % notices)

shutil.rmtree(WORK, ignore_errors=True)
print('%d failed' % len(FAILED) if FAILED else 'all passed')
sys.exit(1 if FAILED else 0)
