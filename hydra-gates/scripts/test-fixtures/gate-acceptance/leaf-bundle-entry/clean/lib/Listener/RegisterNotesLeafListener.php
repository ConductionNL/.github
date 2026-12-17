<?php

/**
 * Registers the notes leaf as a render surface on host objects.
 *
 * SPDX-License-Identifier: EUPL-1.2
 */

declare(strict_types=1);

namespace OCA\LeafPlant\Listener;

class RegisterNotesLeafListener
{
    public function build(): object
    {
        return new LeafDescriptor(
            id: 'leafplant-notes',
            kinds: [LeafDescriptor::KIND_RENDER_SURFACE],
            rendering: new LeafRendering(surfaces: ['detail'], renderMode: 'mount'),
        );
    }
}
