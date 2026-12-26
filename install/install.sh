#!/bin/sh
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
# Install the Fallback Crypto plugin from a copy of this repository on the firewall:
#   sh install/install.sh
# Safe to run again after an update: settings in config.xml are kept. Nothing changes until a provider
# is chosen on the page and applied - or, where config.xml holds one from an earlier install, until
# the end of this script, which applies it again.

set -e
HERE=$(cd "$(dirname "$0")/.." && pwd)

# plugin files: src/ maps to /usr/local
# The public keys a release must be signed with for self-update.py to install it (its
# SIGNED RELEASES) are the set this tree holds and no other: the installed ones go first,
# so a key the tree dropped goes with this install.
rm -rf /usr/local/opnsense/scripts/fallbackcrypto/release-keys
cp -R "${HERE}/src/" /usr/local/
chmod 644 /usr/local/opnsense/scripts/fallbackcrypto/release-keys/*.pub
chmod 755 /usr/local/opnsense/scripts/fallbackcrypto/*.py /usr/local/opnsense/scripts/fallbackcrypto/apply.php \
    /usr/local/opnsense/scripts/fallbackcrypto/place-menu.sh
chmod 644 /usr/local/opnsense/scripts/fallbackcrypto/i18n/ui/source.json
chmod 755 /usr/local/etc/rc.syshook.d/early/05-fallbackcrypto
chmod 644 /usr/local/opnsense/service/conf/actions.d/actions_fallbackcrypto.conf

# syntax check before anything is reloaded
for f in $(find "${HERE}/src" -name '*.php'); do
    php -l "$f" > /dev/null
done
for f in /usr/local/opnsense/scripts/fallbackcrypto/*.py; do
    python3 -m py_compile "$f"
done

# The page's place in the menu: the XGS section where os-xgs-npu is installed, VPN: IPsec where it
# is not. place-menu.sh writes the menu file and says which it chose: "xgs" or "own".
WHERE=$(/usr/local/opnsense/scripts/fallbackcrypto/place-menu.sh)

# reload configd actions, menu and ACL caches
service configd restart > /dev/null
# PHP keeps them in its own temporary directory on 26.7 (/var/lib/php/tmp); /tmp is where they were
rm -f /var/lib/php/tmp/opnsense_menu_cache.xml /var/lib/php/tmp/opnsense_acl_cache.json \
    /tmp/opnsense_menu_cache.xml /tmp/opnsense_acl_cache.json

# selfcheck: begin - written by os-xgs-npu's tools/selfcheck/generate.py from selfcheck.json
# The self-check (selfcheck.py), as after every install or update of the plugin: its hooks made runnable, and
# the check started detached, waiting for an install or update still going on to end - nothing it says, and
# nothing it does, can stop the install. A part whose assumption broke is switched off, one that was off and
# holds again switched back on.
chmod 755 /usr/local/opnsense/scripts/fallbackcrypto/selfcheck.py /usr/local/opnsense/scripts/fallbackcrypto/selfcheck_probe.php \
    /usr/local/etc/rc.syshook.d/start/50-fallbackcrypto-selfcheck \
    /usr/local/etc/rc.syshook.d/update/50-fallbackcrypto-selfcheck
/usr/sbin/daemon -f /usr/local/opnsense/scripts/fallbackcrypto/selfcheck.py --after install --wait > /dev/null 2>&1 || true
# selfcheck: end

# What this install is, for the self-update: the commit, from a git checkout, or from the
# .source-commit stamp that an xgs-image-builder image or the self-update leaves in the tree.
# Without either it is recorded as unknown, and the self-update takes the latest release once.
REV=; RDATE=; RSRC=unknown
if [ -e "${HERE}/.git" ] && REV=$(git -C "${HERE}" rev-parse HEAD 2>/dev/null); then
    RDATE=$(git -C "${HERE}" log -1 --format=%cI 2>/dev/null); RSRC=git
elif [ -s "${HERE}/.source-commit" ]; then
    read -r REV RDATE _ < "${HERE}/.source-commit"; RSRC=stamp
else
    REV=
fi
case ${REV} in *[!0-9a-f]*) REV=; RDATE=; RSRC=unknown ;; esac
install -d -m 0755 /usr/local/share/os-fallbackcrypto
printf '{"commit": "%s", "date": "%s", "source": "%s", "installed_at": %s}\n' \
    "${REV}" "${RDATE}" "${RSRC}" "$(date +%s)" > /usr/local/share/os-fallbackcrypto/installed.json

# The setting applied again where it wants ossl (2026-10-29). A removal takes the Tunables row the
# "only" setting wrote with it and leaves the setting in config.xml, so an install after one comes
# back to where the setting says: ossl loaded, and for "only" the row written again. On an update
# apply.php finds all of it so already and changes nothing. Its answer is printed; a failure there
# does not undo the install.
MODE=$(sed -n '/<FallbackCrypto[ >]/,/<\/FallbackCrypto>/s:.*<mode>\([a-z]*\)</mode>.*:\1:p' \
    /conf/config.xml 2>/dev/null | head -1)
case ${MODE} in
alongside|only)
    echo "Fallback Crypto: applying the setting saved in config.xml (${MODE})"
    /usr/local/opnsense/scripts/fallbackcrypto/apply.php || echo "Fallback Crypto: the setting could not be applied; apply it on the page"
    ;;
esac

if [ "${WHERE}" = xgs ]; then
    echo "Fallback Crypto installed: XGS > Fallback Crypto"
else
    echo "Fallback Crypto installed: VPN > IPsec > Fallback Crypto"
fi
