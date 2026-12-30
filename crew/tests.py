from django.test import Client, TestCase

from .models import Duty


class SchedulingTests(TestCase):
    def setUp(self):
        self.data = dict(title="Workshop", day="2030-05-14", report="08:30",
                         start="09:00", end="11:00", crew=["aya", "leo"])

    def test_review_and_replay(self):
        preview = self.client.post("/book/", self.data).json()
        self.assertEqual(len(preview["guests"]), 6)
        self.assertFalse(Duty.objects.exists())
        post = {"token": preview["token"], "confirm": "yes", "crew": ["sam"]}
        for _ in range(2):
            self.assertTrue(self.client.post("/book/", post).json()["saved"])
        self.assertEqual(Duty.objects.get().crew, ["aya", "leo"])

    def test_report_overlap_and_stale_review(self):
        later = dict(self.data, title="Portraits", report="10:45", start="11:00", end="12:00")
        stale = self.client.post("/book/", later).json()["token"]
        first = self.client.post("/book/", self.data).json()["token"]
        self.client.post("/book/", {"token": first, "confirm": "yes"})
        self.assertEqual(self.client.post("/book/", {"token": stale, "confirm": "yes"}).status_code, 409)
        self.assertEqual(self.client.post("/book/", later).status_code, 409)
        self.assertEqual(self.client.post("/book/", dict(later, report="11:00")).status_code, 200)

    def test_invalid_input(self):
        for data in (dict(crew=["unknown"]), dict(report="09:01"), dict(end="08:59")):
            self.assertEqual(self.client.post("/book/", dict(self.data, **data)).status_code, 400)
        self.assertEqual(self.client.post("/book/", {"token": "invalid", "confirm": "yes"}).status_code, 400)
        self.assertEqual(Client(enforce_csrf_checks=True).post("/book/", self.data).status_code, 403)
