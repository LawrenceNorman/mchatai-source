"""2026-12-15 (AI_INBOX_ARCHITECTURE §5f): reading one attachment, and the list's "has attachments". No network: a fake Gmail.

    cd mchatai-source/microservices/inbox-multi && python3 -m unittest test_read_attachments
"""
import asyncio
import base64
import unittest

import httpx
from fastapi import HTTPException

import main

PNG = b"\x89PNG\r\n\x1a\n picture"
PDF = b"%PDF-1.7 tiny"


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


# The shape of the mail that started this: Yahoo's program attaches a picture WITH a Content-ID, and no HTML names it.
MESSAGE = {
    "id": "m1", "threadId": "t1",
    "payload": {"mimeType": "multipart/mixed", "parts": [
        {"partId": "0", "mimeType": "multipart/alternative", "parts": [
            {"partId": "0.0", "mimeType": "text/plain", "body": {"size": 5, "data": b64url(b"Hello")}},
            {"partId": "0.1", "mimeType": "text/html", "body": {"size": 12, "data": b64url(b"<p>Hello</p>")}}]},
        {"partId": "1", "mimeType": "image/png", "filename": "UW image.png",
         "headers": [{"name": "Content-ID", "value": "<abc-123>"}, {"name": "Content-Disposition", "value": "attachment"}],
         "body": {"size": len(PNG), "attachmentId": "FRESH"}},
        {"partId": "2", "mimeType": "application/pdf", "filename": "plan.pdf", "body": {"size": len(PDF), "data": b64url(PDF)}},
        {"partId": "3", "mimeType": "video/mp4", "filename": "big.mp4",
         "body": {"size": main.MAX_FETCHED_ATTACHMENT_BYTES + 1, "attachmentId": "BIG"}},
    ]},
}


class FakeGmail:
    def __init__(self, with_files=("m1",), more=False, broken=False):
        self.with_files, self.more, self.broken, self.calls = with_files, more, broken, []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        self.calls.append(str(request.url))
        if path.endswith("/messages/m1/attachments/FRESH"):
            return httpx.Response(200, json={"size": len(PNG), "data": b64url(PNG)})
        if path.endswith("/messages/m1"):
            return httpx.Response(200, json=MESSAGE)
        if path.endswith("/messages"):
            if self.broken:
                return httpx.Response(500, text="no")
            return httpx.Response(200, json={"messages": [{"id": i} for i in self.with_files],
                                             **({"nextPageToken": "more"} if self.more else {})})
        return httpx.Response(404, text="not here")


class ReadAttachments(unittest.TestCase):
    def setUp(self):
        self.client, self.token = httpx.AsyncClient, main._get_valid_access_token

        async def token(_email):
            return "unused"
        main._get_valid_access_token = token
        self.use(FakeGmail())

    def tearDown(self):
        main.httpx.AsyncClient, main._get_valid_access_token = self.client, self.token

    def use(self, gmail):
        self.gmail, real = gmail, self.client
        main.httpx.AsyncClient = lambda **kw: real(transport=httpx.MockTransport(gmail))

    def fetch(self, **kw):
        return asyncio.run(main.fetch_attachment("me@example.com", "m1", **kw))

    def test_the_body_names_the_part(self):
        body = asyncio.run(main.fetch_message_body("me@example.com", "m1"))
        picture = body.attachments[0]
        self.assertEqual((picture.filename, picture.partId, picture.contentId), ("UW image.png", "1", "abc-123"))
        self.assertTrue(picture.isInline, "the sender's mark is passed on as it came; the reader decides what is hidden")
        self.assertNotIn("cid:", body.html)

    def test_by_part_by_content_id_and_by_name(self):
        for ask in ({"part_id": "1"}, {"content_id": "abc-123"}, {"filename": "UW image.png", "size": len(PNG)}):
            with self.subTest(ask):
                got = self.fetch(**ask)
                self.assertEqual((got.filename, got.mimeType, got.size), ("UW image.png", "image/png", len(PNG)))
                self.assertEqual(base64.b64decode(got.contentBase64), PNG)

    def test_a_small_file_comes_with_the_message(self):
        self.assertEqual(base64.b64decode(self.fetch(part_id="2").contentBase64), PDF)
        self.assertEqual(len(self.gmail.calls), 1)

    def test_refusals(self):
        for ask, code in (({}, 422), ({"part_id": "9"}, 404), ({"filename": "other.png"}, 404), ({"part_id": "3"}, 413)):
            with self.subTest(ask):
                with self.assertRaises(HTTPException) as caught:
                    self.fetch(**ask)
                self.assertEqual(caught.exception.status_code, code)

    def rows(self, gmail, stamps=("1000000", "9000000")):
        rows = [main.GmailMessage(id=f"m{n}", threadId="t", accountEmail="me@example.com", internalDate=s)
                for n, s in enumerate(stamps, 1)]
        self.use(gmail)

        async def go():
            async with main.httpx.AsyncClient() as client:
                await main._mark_attachments(client, {}, rows)
        asyncio.run(go())
        return [r.hasAttachments for r in rows]

    def test_the_list_is_told_by_gmail(self):
        self.assertEqual(self.rows(FakeGmail()), [True, False])
        self.assertIn("has%3Aattachment", self.gmail.calls[0])
        self.assertIn("after%3A999", self.gmail.calls[0])
        self.assertIn("before%3A9001", self.gmail.calls[0])

    def test_not_known_is_not_no(self):
        self.assertEqual(self.rows(FakeGmail(more=True)), [True, None])
        self.assertEqual(self.rows(FakeGmail(broken=True)), [None, None])
        self.assertEqual(self.rows(FakeGmail(), stamps=(None, None)), [None, None])
        self.assertEqual(self.gmail.calls, [])


if __name__ == "__main__":
    unittest.main()
