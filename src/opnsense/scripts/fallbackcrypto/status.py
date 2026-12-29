#!/usr/local/bin/python3
#-
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
# Origin: os-fallbackcrypto (https://github.com/AbdelmonemAwad/os-fallbackcrypto). These lines bind
# every copy of this file and every work made from it or from any part of it, whole or in excerpt: a
# port, a translation into any human or programming language, a rewording, a restructuring or a
# rewrite, and anything an automated system - a machine-learning model, a code or text generator -
# produces with this file or any part of it as its input. Each such work keeps these lines and the
# BSD-2-Clause licence text, as the licence's first condition requires. Removing, shortening or
# rewording these lines, or presenting such a work without them, infringes the author's copyright.
#
"""
What the page shows, as one JSON object: the host's processor and the features crypto depends on,
which AES-GCM code ossl(4) would use on it, the kernel's crypto providers present now, whether IPsec
is held to software providers, the setting and the tunable that goes with it, whether an Apply would take
out one written by hand, whether the self-check has the setting switched off (selfcheck.py), and the IPsec
SAs the host holds with their algorithms.

    status.py

Read only.
"""

import json
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import safemode                                                          # noqa: E402

CONFIG = '/conf/config.xml'
SAVE_WAIT = 5.0         # seconds a save of config.xml under way is waited for, at most
SAVE_LOOK = 0.1         # and between two looks at it meanwhile
DMESG = '/var/run/dmesg.boot'
FEATURES = ('AESNI', 'PCLMULQDQ', 'AVX', 'MOVBE', 'AVX2', 'SHA', 'AVX512F', 'VAES', 'VPCLMULQDQ')
PROVIDERS = ('aesni', 'ossl', 'ccp', 'qat', 'armv8crypto', 'safexcel')
# The first line setkey -D prints for an SA: its two addresses, at the margin, each followed by its
# port in brackets when the SA is carried in UDP for NAT traversal - "198.51.100.1[4500]
# 203.0.113.5[4500]" (lib/libipsec/pfkey_dump.c, opnsense/src stable/26.7). An IPv6 address may
# carry its scope ("%igb0"). Every other line of an SA is indented, and "No SAD entries.", the one
# other line at the margin, has three words.
ADDRESS = r'[0-9A-Fa-f:.]+(?:%[^\s\[\]]+)?(?:\[\d+\])?'
SA_HEADER = re.compile(r'^' + ADDRESS + ' ' + ADDRESS + r'\s*$')


def run(args):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return ''


def loaded(module):
    try:
        return subprocess.run(['/sbin/kldstat', '-q', '-n', module], timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def processor():
    """The processor's name, and its features as the kernel printed them at boot - None when
    dmesg.boot has no Features2 line, as when the message buffer wrapped before it was kept. Until
    2026-10-29 every feature then read as absent, and a processor that could not be read was taken
    for one without AES-NI."""
    try:
        text = open(DMESG, encoding='utf-8', errors='replace').read()
    except OSError:
        text = ''
    model = re.search(r'CPU: (.+?)\s+\(', text)
    name = model.group(1).strip() if model else run(['/sbin/sysctl', '-n', 'hw.model']).strip()
    # Not anchored to the start of a line: 26.7's kernel begins every boot line with [n], the CPU
    # that printed it (seen on 2026-10-29), and an anchored pattern read every processor as unknown.
    if not re.search(r'Features2=0x[0-9a-f]+<', text):
        return name, None
    flags = set()
    for line in re.findall(r'(?:Features2?|Structured Extended Features\d?|AMD Features2?)=0x[0-9a-f]+<([^>]*)>', text):
        flags.update(line.split(','))
    return name, {f: f in flags for f in FEATURES}


def gcm_path(f):
    """Which AES-GCM ossl's ossl_x86.c takes on this processor (opnsense/src stable/26.7); the model's
    osslGcm() applies the same rule to refuse "ossl only" where the answer is 'none'."""
    if f is None:
        return 'unknown'
    if not f['AESNI']:
        return 'none'
    if f['VAES'] and f['VPCLMULQDQ'] and f['AVX512F']:
        return 'avx512'
    if f['AVX'] and f['PCLMULQDQ'] and f['MOVBE']:
        return 'avx'
    return 'none'


def sas():
    """The SAs in the kernel's database, each with its encryption and authentication.

    Until 2026-10-29 the first line had to be two bare addresses, so an SA behind NAT - its ports in
    brackets - was not counted, and its E: and A: lines were read into the SA listed before it."""
    out = []
    current = None
    for line in run(['/sbin/setkey', '-D']).splitlines():
        if not line.strip():
            continue
        if not line[0].isspace():
            # A new SA, or a line that is none; either way what follows is not the previous SA's.
            current = None
            if SA_HEADER.match(line):
                current = {'pair': line.strip(), 'enc': '', 'auth': ''}
                out.append(current)
        elif current is not None:
            enc = re.search(r'^\s*E: (\S+)', line)
            auth = re.search(r'^\s*A: (\S+)', line)
            if enc:
                current['enc'] = enc.group(1)
            if auth:
                current['auth'] = auth.group(1)
    return out


def config_root(path=CONFIG):
    """config.xml's root element. OPNsense saves the file in place: Config::save() empties it, builds the new text
    and only then writes it, so a read that meets a save finds nothing in it, or a text without its end. It is
    looked at again until it is whole, SAVE_WAIT seconds at most; one that stays broken is an error, as it is to
    ET.parse(), and one that is not there is one at once. It is read in one piece: a save between two would
    spoil what began whole. OPNsense's lock is not waited for: a page's action holds it over a whole file."""
    give_up = time.monotonic() + SAVE_WAIT
    while True:
        try:
            with open(path, 'rb') as handle:
                text = handle.read()
            return ET.fromstring(text)
        except ET.ParseError:
            if time.monotonic() >= give_up:
                raise
        time.sleep(SAVE_LOOK)


def main():
    model, features = processor()
    try:
        root = config_root(CONFIG)
        mode = root.findtext('OPNsense/FallbackCrypto/general/mode') or 'off'
        # A row switches aesni off only with the value 1; until 2026-10-29 any row named so counted,
        # one set to 0 by hand among them.
        tunable = any((item.findtext('tunable') or '') == 'hint.aesni.0.disabled'
                      and (item.findtext('value') or '').strip() == '1'
                      for item in root.findall('sysctl/item'))
        # A row this plugin did not write, by its description as apply.php goes by it: an Apply of anything but
        # "only" takes it out, whatever its value, and the page says so before. Not while the self-check has the
        # choice switched off: then it stays.
        by_hand = safemode.off('driver') is None and any(
            (item.findtext('tunable') or '') == 'hint.aesni.0.disabled'
            and not (item.findtext('descr') or '').startswith('Fallback Crypto') for item in root.findall('sysctl/item'))
    except (OSError, ET.ParseError):
        mode, tunable, by_hand = 'off', False, False
    providers = {}
    for name in PROVIDERS:
        desc = run(['/sbin/sysctl', '-n', 'dev.%s.0.%%desc' % name]).strip()
        if desc:
            providers[name] = desc
    support = run(['/sbin/sysctl', '-n', 'net.inet.ipsec.crypto_support']).strip()
    print(json.dumps({
        'processor': model,
        'features': features or {},
        'ossl_gcm': gcm_path(features),
        'ossl_available': os.path.exists('/boot/kernel/ossl.ko'),
        'ossl_loaded': loaded('ossl'),
        'providers': providers,
        'software_only': support == '33554432',
        'aesni_disabled_next_boot': tunable,
        'aesni_disabled_now': run(['/bin/kenv', '-q', 'hint.aesni.0.disabled']).strip() == '1',
        'hint_by_hand': by_hand,
        'mode': mode,
        'held_off': bool(mode in ('alongside', 'only') and safemode.held('driver')),
        'held_late': bool(mode in ('alongside', 'only') and safemode.late('driver')),
        'sas': sas(),
    }))


if __name__ == '__main__':
    main()
