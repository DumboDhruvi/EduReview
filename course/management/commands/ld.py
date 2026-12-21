import os
from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from course.models import Course, Discussion, Institute, Review, Subject


class Command(BaseCommand):
    help = "Load sample demo courses, reviews, and discussions into the database"

    def handle(self, *args, **kwargs):
        demo_username = os.environ.get("EDUREVIEW_DEMO_USER", "demo_student")
        user, created = User.objects.get_or_create(
            username=demo_username,
            defaults={"email": f"{demo_username}@example.com"},
        )
        if created:
            demo_password = os.environ.get("EDUREVIEW_DEMO_PASSWORD")
            if demo_password:
                user.set_password(demo_password)
            else:
                user.set_unusable_password()
            user.save()

        cs_subject, _ = Subject.objects.get_or_create(name="Computer Science")
        ds_subject, _ = Subject.objects.get_or_create(name="Data Science")
        iit_m, _ = Institute.objects.get_or_create(name="IIT Madras", defaults={"coordinator": "NPTEL"})
        iit_b, _ = Institute.objects.get_or_create(name="IIT Bombay", defaults={"coordinator": "NPTEL"})

        samples = [
            {
                "cid": "noc24-cs01",
                "course_name": "Introduction to Programming in Python",
                "course_length": "12 weeks",
                "course_price": 1000.00,
                "institute": iit_m,
                "teacher_name": "Prof. Sudarshan Iyengar",
                "subjects": [cs_subject],
                "nptel_url": "https://nptel.ac.in/",
                "rating": 5,
                "comment": "Clear explanations and great weekly assignments for beginners.",
                "discussion": "Are the weekly programming assignments auto-graded?",
            },
            {
                "cid": "noc24-ds02",
                "course_name": "Foundations of Machine Learning",
                "course_length": "8 weeks",
                "course_price": 1000.00,
                "institute": iit_b,
                "teacher_name": "Prof. Sunita Sarawagi",
                "subjects": [cs_subject, ds_subject],
                "nptel_url": "https://nptel.ac.in/",
                "rating": 4,
                "comment": "Strong mathematical intuition behind core ML algorithms.",
                "discussion": "Linear algebra basics are very helpful before starting week 2.",
            },
        ]

        created_count = 0
        for item in samples:
            course, was_created = Course.objects.get_or_create(
                course_name=item["course_name"],
                defaults={
                    "cid": item["cid"],
                    "course_length": item["course_length"],
                    "course_price": item["course_price"],
                    "institute": item["institute"],
                    "teacher_name": item["teacher_name"],
                    "start_date": date.today(),
                    "end_date": date.today() + timedelta(days=56),
                    "exam_date": date.today() + timedelta(days=70),
                    "nptel_url": item["nptel_url"],
                },
            )
            if was_created:
                course.subjects.set(item["subjects"])
                Review.objects.create(
                    course=course,
                    user=user,
                    rating=item["rating"],
                    comment=item["comment"],
                )
                Discussion.objects.create(
                    course=course,
                    user=user.username,
                    content=item["discussion"],
                )
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f"Sample data loaded ({created_count} new course(s) created)."))
