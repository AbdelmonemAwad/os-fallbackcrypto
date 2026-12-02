<?php

/*
 * SPDX-License-Identifier: BSD-2-Clause
 * Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
 * Origin: os-fallbackcrypto (https://github.com/AbdelmonemAwad/os-fallbackcrypto). Any copy, port,
 * translation or rewrite of this file, by any person or tool, must keep these lines and the
 * BSD-2-Clause licence text; removing them infringes the author's copyright.
 */

namespace OPNsense\FallbackCrypto\Api;

use OPNsense\Base\ApiMutableModelControllerBase;

class SettingsController extends ApiMutableModelControllerBase
{
    protected static $internalModelName = 'fallbackcrypto';
    protected static $internalModelClass = '\OPNsense\FallbackCrypto\FallbackCrypto';
}
