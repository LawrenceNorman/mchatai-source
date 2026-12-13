"""2026-12-11 (AI_INBOX_ARCHITECTURE §5d): a message with files is composed with every file as an attachment part, and the
checks refuse what Gmail or a reader would trip on. No network: a new message needs no Gmail call to compose.

    cd mchatai-source/microservices/inbox-multi && python3 -m unittest test_attachments
"""
import asyncio
import base64
import email
import email.policy
import unittest

from fastapi import HTTPException

import main


def b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


class ComposeWithAttachments(unittest.TestCase):
    def compose(self, attachments):
        mail = main.OutgoingMailWithAttachments(to="someone@example.com", subject="Clean mutual NDA",
                                                body="Steve, here it is.", attachments=attachments)
        raw, thread = asyncio.run(main._compose("me@example.com", "unused-token", mail, mail.attachments))
        self.assertIsNone(thread)
        return email.message_from_bytes(base64.urlsafe_b64decode(raw), policy=email.policy.default)

    def test_both_files_ride_along_after_the_text(self):
        pdf = b"%PDF-1.7 tiny"
        docx = b"PK\x03\x04 tiny"
        message = self.compose([
            main.OutgoingAttachment(filename="Mutual NDA.pdf", mimeType="application/pdf", contentBase64=b64(pdf)),
            main.OutgoingAttachment(filename="Mutual NDA.docx",
                                    mimeType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                    contentBase64=b64(docx)),
        ])
        self.assertEqual(message["To"], "someone@example.com")
        self.assertTrue(message.is_multipart())
        self.assertEqual(message.get_body(preferencelist=("plain",)).get_content().strip(), "Steve, here it is.")
        files = {part.get_filename(): part.get_content() for part in message.iter_attachments()}
        self.assertEqual(files, {"Mutual NDA.pdf": pdf, "Mutual NDA.docx": docx})

    def test_a_plain_message_is_unchanged(self):
        mail = main.OutgoingMail(to="someone@example.com", subject="Hi", body="Just text.")
        raw, _ = asyncio.run(main._compose("me@example.com", "unused-token", mail))
        message = email.message_from_bytes(base64.urlsafe_b64decode(raw), policy=email.policy.default)
        self.assertFalse(message.is_multipart())

    def test_refusals(self):
        good = b64(b"data")
        for name, kind, content in [
            ("two\nlines.pdf", "application/pdf", good),           # a header break in a filename
            ("../secret.pdf", "application/pdf", good),            # a path, not a file name
            ("a.pdf", "pdf", good),                                # no type/subtype
            ("a.pdf", "application/pdf", "not base64!"),           # not base64
            ("a.pdf", "application/pdf", ""),                      # empty
        ]:
            with self.subTest(name=name, kind=kind):
                with self.assertRaises(HTTPException) as caught:
                    self.compose([main.OutgoingAttachment(filename=name, mimeType=kind, contentBase64=content)])
                self.assertEqual(caught.exception.status_code, 422)
        with self.assertRaises(HTTPException):
            self.compose([])

    def test_too_big_for_gmail(self):
        big = b64(b"x" * (main.MAX_ATTACHMENT_BYTES + 1))
        with self.assertRaises(HTTPException) as caught:
            self.compose([main.OutgoingAttachment(filename="big.pdf", mimeType="application/pdf", contentBase64=big)])
        self.assertIn("MB", caught.exception.detail)


if __name__ == "__main__":
    unittest.main()
