"""Phase BK (Meet, 2026-12-19): busy times and Google Meet events. No network: a fake Google Calendar.

    cd mchatai-source/microservices/inbox-multi && python3 -m unittest test_meet_calendar
"""
import asyncio
import unittest

import httpx
from fastapi import HTTPException

import main

MEET = "https://meet.google.com/abc-defg-hij"


class BusyBlocks(unittest.TestCase):
    def test_only_timed_busy_events_hold_time(self):
        items = [
            {"start": {"dateTime": "2026-12-22T17:00:00Z"}, "end": {"dateTime": "2026-12-22T18:00:00Z"}},          # busy
            {"start": {"date": "2026-12-22"}, "end": {"date": "2026-12-23"}},                                      # all day
            {"transparency": "transparent", "start": {"dateTime": "2026-12-22T19:00:00Z"}, "end": {"dateTime": "2026-12-22T20:00:00Z"}},
            {"status": "cancelled", "start": {"dateTime": "2026-12-22T21:00:00Z"}, "end": {"dateTime": "2026-12-22T22:00:00Z"}},
            {"attendees": [{"self": True, "responseStatus": "declined"}],
             "start": {"dateTime": "2026-12-23T17:00:00Z"}, "end": {"dateTime": "2026-12-23T18:00:00Z"}},
            {"attendees": [{"self": True, "responseStatus": "accepted"}],
             "start": {"dateTime": "2026-12-23T09:00:00-08:00"}, "end": {"dateTime": "2026-12-23T10:00:00-08:00"}},
            {"id": main._meet_event_id("Bk12345678901234"),                                                       # our own Meet event
             "start": {"dateTime": "2026-12-24T17:00:00Z"}, "end": {"dateTime": "2026-12-24T18:00:00Z"}},
        ]
        blocks = main._busy_blocks(items)
        self.assertEqual(len(blocks), 2)
        self.assertEqual(blocks[0][1] - blocks[0][0], 3600000)
        self.assertEqual(blocks[1][0], main._ms("2026-12-23T17:00:00Z"))   # -08:00 read as the same instant


class MeetEventIds(unittest.TestCase):
    def test_one_booking_one_event_id_in_googles_alphabet(self):
        a, b = main._meet_event_id("Bk12345678901234"), main._meet_event_id("Bk12345678901234")
        self.assertEqual(a, b)
        self.assertNotEqual(a, main._meet_event_id("Other1234567890ab"))
        self.assertTrue(set(a) <= set("0123456789abcdefghijklmnopqrstuv"), a)

    def test_body_asks_for_a_meet_link_and_no_google_invites(self):
        body = main._meet_event_body(main.MeetEventRequest(summary="Coffee", start=0, end=1800000, requestId="Bk12345678901234"))
        self.assertEqual(body["conferenceData"]["createRequest"]["conferenceSolutionKey"]["type"], "hangoutsMeet")
        self.assertEqual(body["start"]["dateTime"], "1970-01-01T00:00:00Z")
        self.assertNotIn("attendees", body)


class FakeCalendar:
    """Answers the three calls create_meet_event makes. `exists` = the event was made before."""

    def __init__(self, exists=False, pending=0):
        self.exists, self.pending, self.calls = exists, pending, []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.calls.append((request.method, request.url.path, dict(request.url.params)))
        if request.method == "POST":
            if self.exists:
                return httpx.Response(409, json={"error": {"message": "duplicate"}})
            return httpx.Response(200, json={"id": "x", "htmlLink": "h", **({} if self.pending else {"hangoutLink": MEET})})
        if request.method == "GET":
            if self.pending:
                self.pending -= 1
                return httpx.Response(200, json={"id": "x"})
            return httpx.Response(200, json={"id": "x", "conferenceData": {"entryPoints": [{"entryPointType": "video", "uri": MEET}]}})
        return httpx.Response(405)


class CreateMeetEvent(unittest.TestCase):
    def setUp(self):
        self._tokens, self._valid, self._client, self._sleep = main._read_tokens, main._get_valid_access_token, httpx.AsyncClient, asyncio.sleep
        main._read_tokens = lambda email: {"scope": main.CALENDAR_EVENTS_SCOPE}

        async def valid(email):
            return "tok"
        main._get_valid_access_token = valid

        async def no_wait(_):
            return None
        main.asyncio.sleep = no_wait

    def tearDown(self):
        main._read_tokens, main._get_valid_access_token, httpx.AsyncClient = self._tokens, self._valid, self._client
        main.asyncio.sleep = self._sleep

    def run_with(self, fake):
        real = self._client
        httpx.AsyncClient = lambda *a, **k: real(transport=httpx.MockTransport(fake.handler))
        main.httpx.AsyncClient = httpx.AsyncClient
        req = main.MeetEventRequest(summary="Coffee", start=0, end=1800000, requestId="Bk12345678901234")
        return asyncio.run(main.create_meet_event("me@gmail.com", req))

    def test_creates_with_conference_and_no_invites(self):
        fake = FakeCalendar()
        out = self.run_with(fake)
        self.assertEqual(out.meetUrl, MEET)
        method, _, params = fake.calls[0]
        self.assertEqual((method, params.get("sendUpdates"), params.get("conferenceDataVersion")), ("POST", "none", "1"))

    def test_asking_again_reads_the_same_event(self):
        fake = FakeCalendar(exists=True)
        self.assertEqual(self.run_with(fake).meetUrl, MEET)
        self.assertEqual([c[0] for c in fake.calls], ["POST", "GET"])

    def test_waits_for_a_link_google_is_still_making(self):
        fake = FakeCalendar(pending=2)
        self.assertEqual(self.run_with(fake).meetUrl, MEET)

    def test_refused_without_the_permission(self):
        main._read_tokens = lambda email: {"scope": main.CALENDAR_SCOPE}
        with self.assertRaises(HTTPException) as ctx:
            self.run_with(FakeCalendar())
        self.assertEqual(ctx.exception.status_code, 403)
        self.assertEqual(ctx.exception.detail["service"], "calendar-events")


if __name__ == "__main__":
    unittest.main()
