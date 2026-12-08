import unittest

from job_screening import screen_job


class FakeJob:
    def __init__(self, title="Remote Automation Engineer", location="Worldwide", description="", remote_evidence="Remote jobs feed", tags=None, url="https://jobs.example/1", apply_url=""):
        self.title = title
        self.location = location
        self.description = description
        self.remote_evidence = remote_evidence
        self.tags = tags or ["PLC", "automation"]
        self.url = url
        self.apply_url = apply_url


class JobScreeningTests(unittest.TestCase):
    def test_accepts_remote_iran_worldwide_and_easy_apply(self):
        job = FakeJob(description="Work remotely worldwide. Easy Apply is available.")
        result = screen_job(job)
        self.assertTrue(result["screening_passed"])
        self.assertEqual(result["remote_status"], "confirmed")
        self.assertEqual(result["iran_status"], "confirmed")
        self.assertEqual(result["application_status"], "confirmed")

    def test_accepts_explicit_iran_and_direct_email_application(self):
        job = FakeJob(location="Iran", description="Remote work from Iran. Apply by email with your resume.")
        result = screen_job(job)
        self.assertTrue(result["screening_passed"])
        self.assertIn("Iran", result["iran_evidence"])
        self.assertEqual(result["application_status"], "confirmed")

    def test_remote_alone_does_not_confirm_iran_or_easy_apply(self):
        job = FakeJob(location="Remote", description="Remote electrical engineering role. Apply on our careers site.")
        result = screen_job(job)
        self.assertFalse(result["screening_passed"])
        self.assertEqual(result["iran_status"], "unverified")
        self.assertEqual(result["application_status"], "unverified")

    def test_rejects_explicit_iran_exclusion_even_if_worldwide(self):
        job = FakeJob(description="Worldwide remote role, excluding applicants from Iran. Easy Apply.")
        result = screen_job(job)
        self.assertFalse(result["screening_passed"])
        self.assertEqual(result["iran_status"], "excluded")

    def test_rejects_hybrid_role(self):
        job = FakeJob(description="Worldwide remote role, hybrid schedule requires two days in office. Quick Apply.")
        result = screen_job(job)
        self.assertFalse(result["screening_passed"])
        self.assertEqual(result["remote_status"], "rejected")

    def test_rejects_regional_only_role(self):
        job = FakeJob(location="Remote", description="Remote position for applicants in Europe only. Easy Apply.")
        result = screen_job(job)
        self.assertFalse(result["screening_passed"])
        self.assertEqual(result["iran_status"], "excluded")

    def test_requires_remote_source_evidence(self):
        job = FakeJob(description="Applicants in Iran. Easy Apply.", remote_evidence="")
        result = screen_job(job)
        self.assertFalse(result["screening_passed"])
        self.assertEqual(result["remote_status"], "unverified")

    def test_requires_explicit_simple_application_signal(self):
        job = FakeJob(description="Worldwide remote work. Apply now using our application portal.")
        result = screen_job(job)
        self.assertFalse(result["screening_passed"])
        self.assertEqual(result["application_status"], "unverified")

    def test_accepts_mailto_application_link(self):
        job = FakeJob(description="Remote work from Iran.", apply_url="mailto:jobs@example.com")
        result = screen_job(job)
        self.assertTrue(result["screening_passed"])
        self.assertEqual(result["application_evidence"], "direct email application link")

    def test_rejects_no_applicants_from_iran(self):
        job = FakeJob(description="Worldwide remote role. No applicants from Iran. Easy Apply.")
        result = screen_job(job)
        self.assertFalse(result["screening_passed"])
        self.assertEqual(result["iran_status"], "excluded")

    def test_accepts_global_work_location_phrase(self):
        job = FakeJob(location="Anywhere in the world", description="One-click application.")
        self.assertTrue(screen_job(job)["screening_passed"])


if __name__ == "__main__":
    unittest.main()
