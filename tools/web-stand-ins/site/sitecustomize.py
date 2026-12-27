"""Python loads this file at start: every script of a skill gets the stand-in clock and network."""

import datetime
import urllib.request

import stand_in_web


class FixedDatetime(datetime.datetime):
    @classmethod
    def now(cls, tz=None):
        now = cls.fromisoformat(stand_in_web.NOW)
        return now.astimezone(tz) if tz else now.replace(tzinfo=None)

    @classmethod
    def utcnow(cls):
        return cls.now()


datetime.datetime = FixedDatetime
urllib.request.urlopen = stand_in_web.urlopen
