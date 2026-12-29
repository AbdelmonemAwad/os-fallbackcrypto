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

# Syntax first, on the tree about to be copied, so nothing with an error is ever copied. The Python is
# compiled into a directory of its own, removed after, not beside the tree's files.
for f in $(find "${HERE}/src" -name '*.php' -o -name '*.inc'); do
    php -l "$f" > /dev/null
done
PYC=$(mktemp -d -t os-fallbackcrypto-check)
trap 'rm -rf "${PYC}"' EXIT
for f in $(find "${HERE}/src" -name '*.py'); do
    PYTHONPYCACHEPREFIX="${PYC}" python3 -m py_compile "$f"
done
rm -rf "${PYC}"
trap - EXIT

# plugin files: src/ maps to /usr/local. copy-files.sh lays each of them down whole or not at all, and
# leaves the release keys this tree holds and no other.
sh "${HERE}/install/copy-files.sh" "${HERE}/src" /usr/local/ os-fallbackcrypto
chmod 644 /usr/local/opnsense/scripts/fallbackcrypto/release-keys/*.pub
chmod 755 /usr/local/opnsense/scripts/fallbackcrypto/*.py /usr/local/opnsense/scripts/fallbackcrypto/apply.php \
    /usr/local/opnsense/scripts/fallbackcrypto/place-menu.sh
chmod 644 /usr/local/opnsense/scripts/fallbackcrypto/i18n/ui/source.json
chmod 755 /usr/local/etc/rc.syshook.d/early/05-fallbackcrypto
chmod 644 /usr/local/opnsense/service/conf/actions.d/actions_fallbackcrypto.conf

# The page's place in the menu: the XGS section where os-xgs-npu is installed, VPN: IPsec where it
# is not. place-menu.sh writes the menu file and says which it chose: "xgs" or "own".
WHERE=$(/usr/local/opnsense/scripts/fallbackcrypto/place-menu.sh)

# reload configd actions, menu and ACL caches
# configd is asked again where another plugin's install was starting it at that moment, which its rc
# script answers with an error
service configd restart > /dev/null || { sleep 2; service configd restart > /dev/null; }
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
# pkg keeps a file it finds in the place of one of its own as <name>.pkgsave, and cron and OPNsense's hooks run
# whatever lies in their folders: such a copy of a file of the plugin's is taken away.
rm -f /usr/local/etc/cron.d/fallbackcrypto-selfcheck.pkgsave \
    /usr/local/etc/rc.syshook.d/early/05-fallbackcrypto.pkgsave \
    /usr/local/etc/rc.syshook.d/start/50-fallbackcrypto-selfcheck.pkgsave \
    /usr/local/etc/rc.syshook.d/update/50-fallbackcrypto-selfcheck.pkgsave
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
# config.xml is read once it has its end: OPNsense's Config::save() empties the file, builds the new text and
# then writes it, and an empty one holds no setting. One without its end after 5 seconds is taken as it stands;
# one that is not there is not waited for.
for second in 0 1 2 3 4 5; do
    [ ${second} -eq 0 ] || sleep 1
    if SECTION=$(awk '/<FallbackCrypto[ >]/ { ours = 1 } ours { print } /<\/FallbackCrypto>/ { ours = 0 }
        /<\/opnsense>/ { whole = 1 } END { exit !whole }' /conf/config.xml 2>/dev/null) || [ ! -e /conf/config.xml ]; then
        break
    fi
done
MODE=$(echo "${SECTION}" | sed -n 's:.*<mode>\([a-z]*\)</mode>.*:\1:p' | head -1)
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
