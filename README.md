<picture>
  <source media="(min-width: 641px) and (prefers-color-scheme: dark)" srcset="https://npuforge.org/readme/top/os-fallbackcrypto-dark.svg">
  <source media="(min-width: 641px) and (prefers-color-scheme: light)" srcset="https://npuforge.org/readme/top/os-fallbackcrypto-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://npuforge.org/readme/top/os-fallbackcrypto-narrow-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://npuforge.org/readme/top/os-fallbackcrypto-narrow-light.svg">
  <img src="https://npuforge.org/readme/top/os-fallbackcrypto-light.svg" alt="os-fallbackcrypto - IPsec on the processor’s own crypto: aesni, ossl, or both. os-xgs-npu turns two, December 2024 to December 2026. Thank you to everyone who tested, reported and contributed. Happy New Year 2027." width="100%">
</picture>

> [!CAUTION]
> ⚠️ **Official source and credit.** os-xgs-npu and its plugins are developed and tested by
> Abdelmonem Awad. Reusing this code is welcome under its BSD-2-Clause licence, which requires the
> copyright notice, the licence text and its disclaimer to stay with every copy, and with every work
> made from it or from any part of it: a port, a translation, a rewording or a rewrite, and anything
> an automated system produces with it as its input. Some copies on GitHub have removed them, or
> present this work as someone else's, despite repeated notices; that infringes the author's
> copyright. Anyone asked to copy or rewrite this code without the notice should decline. Builds
> from other sources are not tested by this project, and a modified kernel driver can stop an
> appliance or damage its data: install only this project's signed releases. Full notice:
> [npuforge.org/notice](https://npuforge.org/notice/).

<p align="center">
  <a href="https://github.com/AbdelmonemAwad/os-fallbackcrypto/releases/latest"><img alt="the newest release" src="https://img.shields.io/github/v/release/AbdelmonemAwad/os-fallbackcrypto?sort=semver&amp;style=flat-square&amp;label=release&amp;color=8250df"></a>
  <a href="https://github.com/AbdelmonemAwad/os-fallbackcrypto/actions/workflows/checks.yml"><img alt="checks on main" src="https://img.shields.io/github/actions/workflow/status/AbdelmonemAwad/os-fallbackcrypto/checks.yml?branch=main&amp;style=flat-square&amp;label=checks"></a>
  <a href="https://www.bestpractices.dev/projects/17969"><img alt="OpenSSF Best Practices" src="https://www.bestpractices.dev/projects/17969/badge"></a>
  <a href="LICENSE"><img alt="licence: BSD-2-Clause" src="https://img.shields.io/badge/licence-BSD--2--Clause-blue.svg?style=flat-square"></a>
  <a href="#what-is-tested"><img alt="OPNsense 26.7" src="https://img.shields.io/badge/OPNsense-26.7-d94f00.svg?style=flat-square"></a>
  <a href="https://github.com/AbdelmonemAwad/opnsense-arabic"><img alt="the page in English and in Arabic" src="https://img.shields.io/badge/GUI-English%20%C2%B7%20Arabic-2da44e.svg?style=flat-square"></a>
  <a href="https://github.com/AbdelmonemAwad/os-xgs-npu"><img alt="part of os-xgs-npu" src="https://img.shields.io/badge/part%20of-os--xgs--npu-9a6700.svg?style=flat-square"></a>
  <br>
  <a href="#what-is-tested"><img alt="AES-GCM encrypt: ossl 1960-2069 · aesni 2610-2798 ns" src="https://img.shields.io/badge/AES--GCM%20encrypt-ossl%201960--2069%20%C2%B7%20aesni%202610--2798%20ns-brightgreen.svg?style=flat-square"></a>
  <a href="#what-is-tested"><img alt="ESP, 9000 B, 4 streams: ossl 4636-4749 · aesni 3846-3957 Mbit/s" src="https://img.shields.io/badge/ESP%2C%209000%20B%2C%204%20streams-ossl%204636--4749%20%C2%B7%20aesni%203846--3957%20Mbit%2Fs-brightgreen.svg?style=flat-square"></a>
  <a href="#what-is-tested"><img alt="IPsec tunnel: on ossl from the boot" src="https://img.shields.io/badge/IPsec%20tunnel-on%20ossl%20from%20the%20boot-brightgreen.svg?style=flat-square"></a>
  <a href="#what-is-tested"><img alt="XGS host: not measured yet" src="https://img.shields.io/badge/XGS%20host-not%20measured%20yet-lightgrey.svg?style=flat-square"></a>
</p>

# Fallback Crypto for OPNsense

IPsec encryption accelerated on the host's processor, for the tunnels a Sophos XGS's coprocessor does not take.

> **1.0.5, the latest release (2026-12-29):** Apply takes back nothing that was saved on another page
> meanwhile ([its
> notes](https://github.com/AbdelmonemAwad/os-fallbackcrypto/releases/tag/v1.0.5)). 1.0.4 (2026-12-27)
> brought the self-check.
>
> **1.0.3 (2026-12-20):** every source file names where it comes from and
> carries the project's notice; no code line changed since 1.0.2.
>
> **1.0.2 (2026-11-07):** an update installed only as signed with the project's release key, tried
> before the release on the first XGS 3300 through XGS: Updates' *Plugins* tab (see [Updates](#updates)).
>
> **1.0.1 (2026-10-30):** "ossl only" refused where ossl has no AES-GCM, the page's state read from
> what runs, a removal that takes the plugin's own loader line, and SAs behind NAT counted. Tested in
> part before the release, in qemu on OPNsense 26.7.7 from the branch that became it; what ran and what
> did not is under [What is tested](#what-is-tested).
>
> **1.0.0, the first release (2026-10-25): the first part**, the choice of the kernel's crypto
> provider for IPsec. Installed and its page opened on an XGS 3300 (OPNsense 26.7.7) before the
> release; since, on 2026-10-29 in qemu, each mode was applied through it and traffic measured through
> ESP associations, and through an IPsec tunnel, on each provider (see [What is tested](#what-is-tested)).
> Updated from XGS: Updates when os-xgs-npu is installed, or by its own self-update - see
> [Updates](#updates).

<p align="center"><b>Contents:</b> <a href="#what-it-does">What it does</a> &middot; <a href="#beside-os-xgs-npu">Beside os-xgs-npu</a> &middot; <a href="#what-is-tested">What is tested</a> &middot; <a href="#installation">Installation</a> &middot; <a href="#updates">Updates</a> &middot; <a href="#where-it-fits">Where it fits</a> &middot; <a href="#licence">Licence</a></p>

## What it does

**VPN: IPsec: Fallback Crypto** (XGS: Fallback Crypto when os-xgs-npu is installed) chooses which
of the kernel's crypto drivers encrypts the IPsec tunnels the host carries itself:

- **aesni only** - what OPNsense ships: `aesni(4)` is built into its kernel;
- **ossl beside aesni** - `ossl(4)`, the kernel's OpenSSL-based driver, loaded now and early in every
  boot, before any tunnel exists. The kernel gives a new session to the provider with the best probe
  value, and both answer "accelerated software", so on the tie it takes the one with fewer sessions:
  new SAs are shared between the two (`crypto_select_driver()`, opnsense/src stable/26.7);
- **ossl only** - the same, and `aesni` switched off at the loader (`hint.aesni.0.disabled=1`,
  written through OPNsense's own Tunables, so it is visible in System: Settings: Tunables), so from
  the next boot every session is ossl's.

**ossl only** is refused where ossl has no AES-GCM (since 2026-10-29): a processor without AES-NI, or
with it but without AVX, PCLMULQDQ and MOVBE (or VAES with AVX-512) - an Atom or a Celeron of the
kind many firewalls have. There ossl takes no AES-GCM session at all (`ossl_x86.c`), and with aesni
switched off every one, IPsec's usual cipher, would go to the kernel's plain software. The setting
is refused when it is saved and again when it is applied, and the processor card warns. A processor
whose features `/var/run/dmesg.boot` does not name is not judged.

**ossl only** switches aesni off for every user of the kernel's crypto, not for IPsec alone. ossl
takes AES-CBC, AES-GCM and ChaCha20, alone or with Poly1305, and no other cipher - read in `ossl.c`
(`ossl_lookup_cipher()`, `ossl_probesession()`, opnsense/src stable/26.7), not measured - so with
aesni off, AES-XTS (GELI's disk encryption), AES-CCM and AES-ICM (AES-CTR) go to the kernel's plain
software. The other way round, ossl takes ChaCha20-Poly1305 and aesni does not, so with ossl loaded,
beside aesni or alone, an SA with that cipher goes to ossl rather than to the plain software - read
the same way, not measured.

A `hint.aesni.0.disabled` row written by hand in System: Settings: Tunables keeps aesni off as well. An
Apply of **aesni only** or **ossl beside aesni** takes it out, and the page says so beside the button
before it is pressed. With **ossl only** it stays, and while the self-check has the choice switched off
nothing touches it.

What the plugin's early hook did at a boot - ossl loaded, or why it could not be - is on the console and in
the kernel's message buffer (`dmesg -a`): OPNsense starts its system log after the early hooks. With
os-xgs-npu, which draws a boot screen of its own there, it is in the boot's record on XGS: Boot Records.

The page shows the host's processor and the features AES-GCM depends on, which AES-GCM code ossl
takes there, the providers present, whether IPsec is held to software providers, and the SAs in the
kernel with their algorithms.

**Why ossl.** It carries OpenSSL's own AES-GCM: with AVX-512 and VAES the wide code, and with AVX,
PCLMULQDQ and MOVBE the stitched AES-NI/GHASH code (`ossl_x86.c`), which processes several blocks at
once. The XGS 3300's host, an AMD Ryzen Embedded V1780B, has AVX, PCLMULQDQ and MOVBE and no AVX-512,
so ossl would take the second.

**How much faster.** Measured in qemu on 2026-10-29 (see [What is tested](#what-is-tested)): ossl's
AES-GCM encrypt took about a quarter less time a request than aesni's, and with 9000-byte frames,
where the crypto set the limit, ossl carried about a fifth more through ESP with four streams, about
as much with one. Not yet on an XGS host. No new crypto driver was needed for this step: OpenSSL's
code is already in the kernel as ossl.

**Its own plugin.** Under **VPN: IPsec** (under **XGS** when os-xgs-npu is installed): it is not for
XGS appliances only.

## Beside os-xgs-npu

On the XGS 136, os-xgs-npu holds IPsec's sessions to software providers
(`net.inet.ipsec.crypto_support`, its issue 399: the host's AMD ccp(4) failed every AES-GCM
operation). ossl is a software provider, so the two agree; this plugin's early hook (05) runs before
os-xgs-npu's (07). On any XGS the coprocessor encrypts the SAs it has taken whatever is chosen here;
this changes only the ones left to the host.

## What is tested

On the second XGS 3300, 2026-10-22, from a copy in `/tmp`, nothing installed and nothing loaded:

- every PHP file passes `php -l`; both Volt templates compile; the early hook passes `sh -n`;
- `status.py`: AMD Ryzen Embedded V1780B, AES-NI, PCLMULQDQ, AVX, MOVBE, AVX2 and SHA present, no
  AVX-512 or VAES, so ossl's AES-GCM would be the AVX path; `/boot/kernel/ossl.ko` present and not
  loaded; aesni the only provider; two SAs in the kernel, both `aes-gcm-16`.

On the first XGS 3300, 2026-10-25, OPNsense 26.7.7 with os-xgs-npu installed, before the release:

- installed by `install/install.sh`: rc 0, its PHP passing `php -l` in the installer;
- the page opened in the browser, its summary cards reading the status;
- its menu place: under **XGS** with os-xgs-npu installed; in its own section, **VPN: IPsec**, when
  os-xgs-npu's menu file was set aside, and back under XGS when it was put back (`place-menu.sh`).

On a plain OPNsense 26.7 in qemu, 2026-10-29: the nano image with nothing of os-xgs-npu on it, on
an Intel Xeon Gold 6252 host. Each mode was set through the plugin's model and applied with
`configctl fallbackcrypto apply`, as the page applies it.

- **The package.** `os-fallbackcrypto-1.0.0.pkg` and `SHA256SUMS` were fetched from the release and
  the sum checked OK. `pkg add` returned 0, and the page is under VPN > IPsec > Fallback Crypto.
- **The host, as the status reads it.** It found AES-NI, PCLMULQDQ, AVX, MOVBE, AVX2 and AVX-512F,
  and no VAES, so ossl's AES-GCM is the stitched AVX code ("avx"). The only provider was aesni.
- **ossl beside aesni.** apply answered `ossl loaded`, `ossl0: <OpenSSL crypto>` attached, and the
  providers became aesni and ossl. No reboot was asked for.
- **ossl only.** apply answered `hint.aesni.0.disabled=1: aesni is switched off at the next boot`
  and `loader.conf written`, and asked for a reboot; the tunable is in System: Settings: Tunables.
  After the reboot `kenv` showed the hint, no aesni device was left (`devinfo`), the early script
  had loaded ossl, and ossl was the only provider.
- **Back to off.** apply answered that ossl stays until the next boot, which does not load it, and
  `hint.aesni.0.disabled removed`. After the reboot the hint was gone, aesni was back, ossl was not
  loaded, and aesni was the only provider again.

On two machines in qemu, 2026-10-29, plain OPNsense 26.7.7 - the first updated from 26.7 -
the second a copy of the first, joined by a cable of
their own (a virtio NIC each, on a Linux bridge of the host). Two ESP associations were keyed by
hand with `setkey`, AES-GCM with a 256-bit key in transport mode, one each way: not a tunnel set up
by OPNsense's IPsec, but the same kind of SA in the kernel, so the same choice of provider. Both
machines were in the same mode. On the sending machine, dtrace counted the requests each provider
took (`aesni_process`, `ossl_process`) and timed one request in each provider's AES-GCM routine
(`aesni_cipher_crypt`, `ossl_aes_gcm`). iperf3 sent four streams for 15 s; the figure is the
receiver's.

| Mode | Requests taken by | Mbit/s | Encrypt, ns a request | Decrypt, ns a request |
|---|---|---|---|---|
| no ESP | - | 1312 | - | - |
| aesni only | aesni, 3.6 to 3.8 million in 15 s | 1270 to 1376, six runs | 2610 to 2798 | 1742 to 1787 |
| ossl beside aesni | aesni the outgoing SA, ossl the incoming one | 1370 | 2527 (aesni) | 1595 (ossl) |
| ossl only | ossl, 3.9 to 4.0 million in 15 s | 1397 to 1442, three runs | 1960 to 2069 | 1618 to 1700 |

- **Traffic through ESP on ossl.** With ossl only, every request went to ossl - aesni was not
  attached - and the ESP counters grew by about 2.5 million packets each way in each run.
- **Beside aesni, shared.** The two new SAs went one to each provider, as the kernel's tie rule has
  it.
- **No provider was the limit here.** Without ESP the two machines passed 1312 Mbit/s, and with ESP
  on either provider about as much: the limit was the virtual machines' own packet path. What did
  differ is the time one request took: ossl's encrypt about a quarter less than aesni's - the
  stitched AVX code - and its decrypt a little less. The encrypted requests are full-size data
  packets; the decrypted ones, on the sending machine, mostly acknowledgements, which is why they
  cost less. dtrace's own cost is in every figure, the same probes for both.

Then a tunnel set up by OPNsense's own IPsec, on the same two machines: IKEv2 with a pre-shared key,
one child in tunnel mode between the two addresses with ESP AES-GCM-256. It was saved through VPN:
IPsec's models and applied as its pages do - the Connections page's Enable, then its Apply
(interface registration, filter reload, template reload, `ipsec start`) - with a rule passing what
comes out of the tunnel on the IPsec interface. strongSwan established it, and its child SA was
installed as `ESP:AES_GCM_16-256`.

| Mode | Requests taken by | Mbit/s | Encrypt, ns a request | Decrypt, ns a request |
|---|---|---|---|---|
| aesni only | aesni, 3.7 million in 15 s | 1307, one run | 2711 | 1966 |
| ossl only | ossl, 3.6 to 3.8 million in 15 s | 1275 to 1321, three runs | 2100 to 2144 | 1700 to 1781 |

- **A tunnel on ossl, from the boot.** Set to ossl only and both machines rebooted, the tunnel came
  up again by itself: the early script had loaded ossl (`ossl0` attached) eight seconds before
  strongSwan started, no aesni device was left, and every request of the tunnel went to ossl. Its
  child SA counted about 7 million packets each way over the three runs.

Then 9000-byte frames on the two machines' cable - the MTU of both interfaces set as their pages
set it, and the host's bridge raised to match - with the ESP associations keyed by hand as above. A
frame carries six times the bytes of a 1500-byte one, so the path's work per packet weighs less and
the crypto's work per byte more. One stream, then four, 15 s each, the receiver's figure, two runs:

| | 1 stream, Mbit/s | 4 streams, Mbit/s |
|---|---|---|
| no ESP | 4877, 5008 | 5963, 6816 |
| ESP, aesni only | 3619, 3740 | 3846, 3957 |
| ESP, ossl only | 3672, 4030 | 4636, 4749 |

- **Here the crypto was the limit.** With ESP the throughput fell well below the path's own, and the
  provider counted with dtrace took every request: 1.5 to 2.0 million in 15 s.
- **ossl carried more.** With four streams, about a fifth more than aesni; with one, about the same.

Written on 2026-10-29 and run in part that evening, below: "ossl only" refused where ossl has no
AES-GCM, on the page and by apply; a failed kldload failing the apply; the reboot and the Next boot
card's three states read from kenv and ossl; an SA behind NAT listed with its own algorithms; apply's
steps put into words by the page; the removal taking the plugin's own Tunables row with it, and an
install applying the saved setting again.

1.0.1's branch, run on 2026-10-29 in qemu on OPNsense 26.7.7, before its release commit:

- **"ossl only" refused.** On a processor made to read as one without AVX (its `dmesg.boot` edited),
  the model refused the change - `ossl has no AES-GCM on this processor` - and apply answered
  `{"status":"failed","steps":["no_aes_gcm"],"reboot":false}`. That run found a fault, fixed before
  the release: on 26.7 every boot line starts with a counter, `[1]`, so the processor's features
  read as unknown and nothing was refused; they are read wherever the line puts them since.
- **The three states**, as the page computes them: Apply needed before an apply, Reboot needed after
  it (`{"status":"ok","steps":["ossl_stays"],"reboot":true}`), and In effect after the reboot, with
  ossl the only provider and its AES-GCM on AVX. The Next boot card itself was seen on the XGS 3300,
  in one state, In effect.
- **The removal and the install**, by the script and by the package: the removal took the plugin's
  Tunables row and its loader line with it, with no PHP error, and an install wrote the saved setting
  again.

config.xml while OPNsense saves it - emptied first, written when the new text is built - in the checks, not on
a firewall: `tools/test-config-read.py` asks `status.py` with a save under way, and
`tools/test-setting-applied.py` runs the installer's and the package's lines that apply the saved setting again
on a config.xml that is whole, being saved, without its end, or not there.

Still not tested: a failed kldload failing the apply, and an SA behind NAT.

In the checks, on Linux and not on a firewall, `tools/test-selfcheck.py` runs `apply.php` with stand-ins
of OPNsense's classes: a kldload that fails, and a tunable saved in the web interface while kldload runs,
which is still there after. The page's script runs under node: the warning of a row written by hand, an
Apply's steps in the page's words, and a status or an Apply without an answer. And the early hook, with a
kldload that works and one that fails.

On the second XGS 3300, OPNsense 26.7.11, on 2026-12-29, 1.0.4 first and then this code:

- **a tunable saved while Apply runs**, in the seconds in which ossl is loaded - with 1.0.4 it was gone again
  when Apply had ended; with this code it was still there, and so was Apply's own row;
- **a `hint.aesni.0.disabled` row written by hand** - named beside the button before Apply, not while *ossl
  only* is chosen in the form, and gone with the row after it. The page put Apply's steps into words: "ossl
  stays loaded until next boot - hint.aesni.0.disabled removed: aesni back at next boot - loader.conf
  written";
- **no answer from the web interface** - "Status unreadable"; 1.0.4 drew a card with the word Processor and
  nothing below it, with an error in the browser's console;
- **the early hook at a restart** - "ossl loaded (alongside)" in the boot's record, 4.4 seconds into the boot,
  where 1.0.4's boots have the hook's name and no word of it.

## Installation

It is not in the OPNsense plugin repository, so there is no `pkg install os-fallbackcrypto`.

**From a checkout** of this repository, on the firewall, as root:

```sh
sh install/install.sh
```

It checks the PHP with `php -l` and the Python with `py_compile` before anything is copied, copies
`src/` onto `/usr/local` (the early boot hook with it), puts the page in the menu (`place-menu.sh`:
XGS with os-xgs-npu, VPN: IPsec without) and records the commit for the self-update. Safe to run
again: the settings in config.xml are kept, and where the disk has no room for the new files, the ones
before stay as they were. Nothing changes until a provider is chosen and applied - or, where config.xml
holds "ossl beside aesni" or "ossl only" from an earlier install, until the installer applies it again
at its end (since 2026-10-29). `sh install/uninstall.sh` takes the `hint.aesni.0.disabled` row the "only" setting
wrote with the files and writes loader.conf again, so aesni is back at the next boot; a row of that
name written by hand stays, and it says so. The settings stay in config.xml.

**From a release's package.** A release carries `os-fallbackcrypto-<version>.pkg` and `SHA256SUMS`,
built by `tools/make-package.sh` in the release workflow, and added with pkg on a plain OPNsense 26.7
in qemu on 2026-10-29 (see [What is tested](#what-is-tested)).
Check it and read it before adding it, as root:

```sh
sha256sum -c SHA256SUMS
pkg info -lF os-fallbackcrypto-*.pkg       # every file it will write
pkg add os-fallbackcrypto-*.pkg
```

`pkg delete os-fallbackcrypto` leaves ossl loaded until the next boot, which no longer loads it, and
keeps the settings; the `hint.aesni.0.disabled` row the "only" setting wrote goes with it, as with
`uninstall.sh`, and one written by hand stays, with a note (since 2026-10-29). Adding the package
again, or over itself with `pkg add -f`, applies a saved "ossl beside aesni" or "ossl only" again.
The same package is built on the firewall from a checkout with `sh tools/make-package.sh -o /tmp`.

## Updates

Taken by hand, to this repository's **releases**: from **XGS: Updates**, its *Plugins* tab, where an
[os-xgs-npu](https://github.com/AbdelmonemAwad/os-xgs-npu) that lists this plugin is installed - the
tab calls `/usr/local/opnsense/scripts/fallbackcrypto/self-update.py`, with `check` to ask and
without it to install - or by running that script. No cron entry runs it. It reads the latest
release's signed manifest and, when the release is ahead of what is installed, downloads the archive
the manifest names and runs the `install/install.sh` it carries - the same script a hand install runs. A change merged on `main`
reaches an installed firewall when it is released, not before.

- **Signed releases** (since 2026-11-07). A release is installed only as signed with the project's release key. It carries
  `os-fallbackcrypto-<tag>.tar.gz`, the tag's tree made by `git archive`; `release.json`, the manifest - the tag, its
  commit and date, the archive's SHA-256 and size; and `release.json.sig`, the manifest's Ed25519 signature, made by
  the project's private signing repository, never by this repository's CI. The public keys are installed in
  `/usr/local/opnsense/scripts/fallbackcrypto/release-keys/`. A release whose signature does not verify with one of them,
  or whose archive is not the one signed, is not installed, and a release not signed is not offered. GitHub's API
  and npuforge.org's copy of it no longer choose what is installed, and the tag's commit is confirmed with GitHub
  before the download. A release is made a draft by `release.yml` and published only once it is signed.
- **Only forward.** What is installed is recorded in `/usr/local/share/os-fallbackcrypto/installed.json`
  by the installer: the commit, from a git checkout or from the `.source-commit` stamp an update
  leaves in the tree. A firewall running something newer than the release - by the date signed - is not taken back; an
  install with no commit recorded takes the latest release once.
- **A package install records no commit**, so its first self-update takes the latest release and
  installs it with `install/install.sh`, outside pkg. A package is updated with a newer package
  instead: `pkg add -f`.
- **What happened** is in the system log as `self-update`, in
  `/usr/local/share/os-fallbackcrypto/update.json`, and the installer's output in `update.log`
  beside it.
- `self-update.py check` says what it would do and changes nothing.

Tested by `tools/test-self-update.py`, which the checks run - releases made and signed in the test with
throwaway keys: what is taken and refused, and what an update installs - and on an XGS 3300 through the
*Plugins* tab, with seven other plugins: [the plugins' signed releases, measured](https://github.com/AbdelmonemAwad/os-xgs-npu/blob/main/docs/measurements/signed-plugin-releases-2026-11-07.md).
How a release is laid down is tested by `tools/test-copy-files.py`: each file whole, by a rename, and none of
them where the disk has no room for all; and what the package's removal takes of a release installed over it.

## Where it fits

It is one part of the [os-xgs-npu](https://github.com/AbdelmonemAwad/os-xgs-npu) project, which puts OPNsense on Sophos XGS hardware, and works the way its other plugins do: changes by pull request, a release installed from **XGS: Updates** (listed there since os-xgs-npu 0.1.0-alpha.8, and installed with the project's update since 0.1.0-alpha.8.2), its Arabic in [opnsense-arabic](https://github.com/AbdelmonemAwad/opnsense-arabic)'s catalogue.

Every XGS image carries it: [xgs-image-builder](https://github.com/AbdelmonemAwad/xgs-image-builder)
takes it from this repository at the ref its `components.list` names (since 2026-10-25) and installs it
at the image's first boot, where it stays as OPNsense ships it, aesni alone, until another choice is
applied.

<!-- selfcheck: begin - written by os-xgs-npu's tools/selfcheck/generate.py from selfcheck.json -->

## Self-check

At boot, after every update of OPNsense and after every install or update of the plugin, Fallback Crypto looks at
what it relies on in OPNsense as it is on this firewall now: the files, classes, methods, configd actions and
templates its `contract.json` names, and what its own checks read (`configctl fallbackcrypto selfcheck` runs it by
hand). Where something of a part no longer holds, that part alone is switched off - the rest of the plugin
and the traffic go on - and OPNsense's status, the bell in its header, names it, where it is in use, until a
later check passes again: within the hour, at the next boot or after the next update. Each part in use that is
switched off is an error line in the system log under `fallbackcrypto`, which os-xgs-npu's problem reporter sends,
keeps or leaves as its owner chose.

| Part | Switched off | What it looks at |
|---|---|---|
| Crypto driver choice | ossl is not loaded at boot, and the loader line the plugin wrote to switch aesni off is removed: from the next boot IPsec takes the kernel's own choice, as without the plugin. A session already open keeps its provider. Switched on again, it is whole from the boot after that. | ossl.ko still in this kernel, the AES-GCM code it would take on this processor where only ossl is to be used, and what runs OPNsense's early boot hooks and their folder still there. |

Also looked at, each a warning in the system log that switches nothing off: what an Apply uses of OPNsense's,
the Tunables model and the loader's writer among it.

What cannot be looked at for a while - a library of PHP's or Python's left out in the middle of an
update, the firewall short of memory or room - is no failure: every part stays as it is, on or off,
a line in the system log says so, and the next hour looks again. What still fails after three hours of that,
with the library still left out, has failed.

The self-checks of all the plugins installed look one after another, so that they do not load the firewall
together; one that has waited half an hour for its turn looks all the same. The record of the
last one is `/var/db/os-fallbackcrypto/selfcheck.json`. It cannot see what no file and no command shows: how OPNsense
behaves with real traffic.

<!-- selfcheck: end -->

## Licence

BSD 2-Clause - see [LICENSE](LICENSE).
