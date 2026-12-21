from datetime import date, timedelta
from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Course, Discussion, Institute, Review, Subject


class EduReviewViewsAndModelsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", email="alice@example.com", password="test-only-password")
        self.subject_cs = Subject.objects.create(name="Computer Science")
        self.subject_math = Subject.objects.create(name="Mathematics")
        self.institute = Institute.objects.create(name="IIT Madras", coordinator="NPTEL")
        self.course = Course.objects.create(
            cid="noc24-cs01",
            course_name="Intro to Algorithms",
            course_length="12 weeks",
            course_price=1000.00,
            institute=self.institute,
            teacher_name="Prof. Example",
            start_date=date.today(),
            end_date=date.today() + timedelta(days=84),
            exam_date=date.today() + timedelta(days=90),
            nptel_url="https://nptel.ac.in/",
        )
        self.course.subjects.add(self.subject_cs)

    def test_model_str_representations(self):
        review = Review.objects.create(course=self.course, user=self.user, rating=5, comment="Great!")
        discussion = Discussion.objects.create(course=self.course, user=self.user.username, content="Helpful?")
        self.assertEqual(str(self.subject_cs), "Computer Science")
        self.assertEqual(str(self.institute), "IIT Madras")
        self.assertEqual(str(self.course), "Intro to Algorithms")
        self.assertIn("alice", str(review))
        self.assertIn("alice", str(discussion))

    def test_home_page(self):
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "EduReview")
        self.assertContains(resp, "Computer Science")
        self.assertContains(resp, "Intro to Algorithms")

    def test_search_all_modes(self):
        # Empty query lists available courses
        resp_all = self.client.get(reverse("search"))
        self.assertEqual(resp_all.status_code, 200)
        self.assertContains(resp_all, "Intro to Algorithms")

        # Text mode
        resp_text = self.client.get(reverse("search"), {"query": "Algorithms", "mode": "text"})
        self.assertEqual(resp_text.status_code, 200)
        self.assertContains(resp_text, "Intro to Algorithms")

        # Subject mode
        resp_subj = self.client.get(reverse("search"), {"query": "Computer", "mode": "subject"})
        self.assertEqual(resp_subj.status_code, 200)
        self.assertContains(resp_subj, "Intro to Algorithms")

        # Institution mode (previously raised FieldError)
        resp_inst = self.client.get(reverse("search"), {"query": "IIT Madras", "mode": "institution"})
        self.assertEqual(resp_inst.status_code, 200)
        self.assertContains(resp_inst, "Intro to Algorithms")

        # No match
        resp_none = self.client.get(reverse("search"), {"query": "NonexistentCourseXYZ", "mode": "text"})
        self.assertEqual(resp_none.status_code, 200)
        self.assertContains(resp_none, "No courses found")

    def test_auth_pages_and_flow(self):
        # Previously raised TemplateDoesNotExist for course/base.html
        self.assertEqual(self.client.get(reverse("login")).status_code, 200)
        self.assertEqual(self.client.get(reverse("signup")).status_code, 200)

        # Sign up new user
        signup_resp = self.client.post(
            reverse("signup"),
            {
                "username": "bob",
                "email": "bob@example.com",
                "password1": "strong-pass-123!",
                "password2": "strong-pass-123!",
            },
        )
        self.assertRedirects(signup_resp, reverse("home"))
        self.assertTrue(User.objects.filter(username="bob").exists())

        # Logout
        logout_resp = self.client.get(reverse("logout"))
        self.assertRedirects(logout_resp, reverse("home"))

        # Login again
        login_resp = self.client.post(reverse("login"), {"username": "alice", "password": "test-only-password"})
        self.assertRedirects(login_resp, reverse("home"))

    def test_course_detail_auth_guard_and_submissions(self):
        url = reverse("course_detail", args=[self.course.course_name])

        # Anonymous GET succeeds and prompts login
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Intro to Algorithms")
        self.assertContains(resp, "log in")

        # Anonymous POST redirects to login instead of raising ValueError
        anon_post = self.client.post(url, {"review": "1", "rating": 5, "comment": "Anon"})
        self.assertEqual(anon_post.status_code, 302)
        self.assertIn("/login/", anon_post["Location"])
        self.assertEqual(Review.objects.count(), 0)

        # Authenticated review & discussion submissions
        self.client.force_login(self.user)
        rev_resp = self.client.post(url, {"review": "1", "rating": 4, "comment": "Solid course!"})
        self.assertRedirects(rev_resp, url)
        self.assertEqual(Review.objects.count(), 1)

        disc_resp = self.client.post(url, {"discussion": "1", "content": "Is there a prerequisite?"})
        self.assertRedirects(disc_resp, url)
        self.assertEqual(Discussion.objects.count(), 1)
        self.assertEqual(Discussion.objects.first().user, "alice")

        # Average rating rendered
        detail_resp = self.client.get(url)
        self.assertContains(detail_resp, "4.0 / 5")
        self.assertContains(detail_resp, "Solid course!")
        self.assertContains(detail_resp, "Is there a prerequisite?")

    def test_ld_seed_command_idempotent(self):
        out = StringIO()
        call_command("ld", stdout=out)
        self.assertIn("2 new course(s) created", out.getvalue())

        out_second = StringIO()
        call_command("ld", stdout=out_second)
        self.assertIn("0 new course(s) created", out_second.getvalue())
