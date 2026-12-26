#!/usr/local/bin/python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
# Origin: os-fallbackcrypto (https://github.com/AbdelmonemAwad/os-fallbackcrypto). These lines bind
# every copy of this file and every work made from it or from any part of it, whole or in excerpt: a
# port, a translation into any human or programming language, a rewording, a restructuring or a
# rewrite, and anything an automated system - a machine-learning model, a code or text generator -
# produces with this file or any part of it as its input. Each such work keeps these lines and the
# BSD-2-Clause licence text, as the licence's first condition requires. Removing, shortening or
# rewording these lines, or presenting such a work without them, infringes the author's copyright.
"""Fallback Crypto's self-check: what is its own. The common part - when it runs, the contract read on this
firewall, the safe mode, the record - is selfcheck_core.py, written here by os-xgs-npu's
tools/selfcheck/generate.py from selfcheck.json (os-xgs-npu's docs/selfcheck.md).

    selfcheck.py [--after boot|update|install|recheck] [--wait] [--status]

THE PART. "driver": the choice of the kernel's crypto driver for IPsec - ossl(4) loaded at boot by
early/05-fallbackcrypto, and, with "ossl only", aesni switched off at the loader (hint.aesni.0.disabled=1).
An update that leaves the kernel without ossl.ko, or with an ossl that has no AES-GCM code for this
processor, leaves "ossl only" with neither driver: every AES-GCM session in plain software. Off, the early hook
loads nothing and apply.php - run now - takes the loader line out, as with the setting off: from the next boot
IPsec takes the kernel's own choice. A session already open keeps its provider. Back on, apply.php puts it back: it is
whole again from the boot after that. A hint.aesni.0.disabled row the plugin did not write stays either way, and its
line in loader.conf; and at a boot whose loader has aesni switched off all the same, the hook still loads ossl, the one
driver left. With the setting off nothing of the plugin's is in place, and nothing is run.

Only what makes the choice in place wrong, or dead, switches it off: the kernel's modules, and what runs the early
hook. What an Apply alone uses - the Tunables model, the loader's writer - is a warning.

ITS CHECKS, beside the common one (opnsense-driver):
  ossl-module   /boot/kernel/ossl.ko in this kernel, where the setting loads it; no answer while there is no kernel
                in /boot/kernel, between an old one moved away and a new one put in its place
  ossl-gcm      the AES-GCM code ossl takes on this processor (status.gcm_path()), where only ossl is to be used

Never fails its caller: prints one JSON object and exits 0 (selfcheck_core.main()).
"""
import json
import os
import re
import sys
import syslog

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import selfcheck_core as core                                            # noqa: E402

status = core.own('status')

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = '/conf/config.xml'
KERNEL = '/boot/kernel/kernel'
OSSL = '/boot/kernel/ossl.ko'
LOADER = '/boot/loader.conf'


def mode():
    """The setting, as the early hook reads it: off, alongside or only. No answer where config.xml cannot be read
    (core.config()): a setting not read is not one that is off."""
    return (core.config(CONFIG).findtext('OPNsense/FallbackCrypto/general/mode') or 'off').strip()


def chosen():
    """Whether the setting has ossl, and with it something of the plugin's in place."""
    return mode() in ('alongside', 'only')


@core.check('ossl-module', 'driver')
def ossl_module():
    if not chosen() or os.path.exists(OSSL):
        return ''
    if not os.path.exists(KERNEL):
        raise core.Unlooked('no kernel in %s now' % os.path.dirname(KERNEL))
    return 'this kernel has no ossl.ko'


@core.check('ossl-gcm', 'driver')
def ossl_gcm():
    if mode() != 'only':
        return ''
    _name, features = status.processor()
    path = status.gcm_path(features)
    return 'ossl has no AES-GCM code for this processor: every AES-GCM session would be the kernel\'s plain software' \
        if path == 'none' else ''


def in_use():
    return {'driver': chosen()}


def switch(part, now_off):
    """apply.php, told that the self-check runs it, which reads the record: the plugin's loader line taken out while off,
    put back when on. The loader reads it at a boot alone: back on, and this boot was without it, the log says so."""
    if part != 'driver' or not chosen():
        return
    ran = core.step([core.PHP, os.path.join(HERE, 'apply.php'), 'selfcheck'], timeout=120, undone=core.answered)
    if not now_off and json.loads(ran.stdout.splitlines()[-1]).get('reboot'):
        core.log(syslog.LOG_WARNING, 'the choice of crypto driver counts whole from the next boot: until then IPsec has the '
                                     'drivers this boot started with')


def by_hand():
    """Whether a hint.aesni.0.disabled row this plugin did not write switches aesni off: its description does not
    begin as the plugin's does, which is what apply.php and the uninstaller go by."""
    items = core.config(CONFIG).findall('sysctl/item')
    return any((item.findtext('tunable') or '') == 'hint.aesni.0.disabled' and
               (item.findtext('value') or '').strip() == '1' and
               not (item.findtext('descr') or '').startswith('Fallback Crypto') for item in items)


def residue(part):
    """The loader line that switches aesni off still in loader.conf while the choice is off - but for one the owner
    wrote, which stays, and where the setting has no ossl: a line of the plugin's is an Apply's to take out then."""
    if part != 'driver' or not chosen():
        return False
    try:
        with open(LOADER, encoding='utf-8', errors='replace') as handle:
            left = any(re.match(r'\s*hint\.aesni\.0\.disabled\s*=\s*"?1', line) for line in handle)
    except OSError:
        return False
    return left and not by_hand()


if __name__ == '__main__':
    sys.exit(core.main(sys.argv[1:], sys.modules[__name__]))
