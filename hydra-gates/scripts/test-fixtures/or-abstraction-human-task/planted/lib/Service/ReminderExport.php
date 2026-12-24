<?php

/**
 * SPDX-License-Identifier: EUPL-1.2
 */

namespace OCA\FixtureApp\Service;

/**
 * Puts a reminder in the user's calendar.
 */
class ReminderExport
{
    public function ics(string $uid, string $title): string
    {
        return "BEGIN:VCALENDAR\r\nBEGIN:VTODO\r\nUID:" . $uid . "\r\nSUMMARY:" . $title . "\r\nEND:VTODO\r\nEND:VCALENDAR\r\n";
    }
}
