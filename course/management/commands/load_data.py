from pathlib import Path

import pandas as pd
from django.core.management.base import BaseCommand, CommandError

from course.models import Course, Institute, Subject

DEFAULT_EXCEL_PATH = Path(__file__).resolve().parent / "database.xlsx"


class Command(BaseCommand):
    help = "Load courses from an Excel file"

    def add_arguments(self, parser):
        parser.add_argument(
            "--path",
            default=str(DEFAULT_EXCEL_PATH),
            help="Path to the Excel file containing NPTEL courses.",
        )

    def handle(self, *args, **options):
        excel_path = Path(options["path"])
        if not excel_path.exists():
            raise CommandError(f"Excel file not found: {excel_path}")

        df = pd.read_excel(excel_path, skiprows=10)
        added = 0

        for _, row in df.iterrows():
            subject_name = str(row["subjects"]).strip()
            subject, _ = Subject.objects.get_or_create(name=subject_name)

            institute_name = str(row["institute"]).strip()
            institute, _ = Institute.objects.get_or_create(name=institute_name)

            course, created = Course.objects.get_or_create(
                course_name=str(row["course_name"]).strip(),
                defaults={
                    "cid": row.get("cid", None),
                    "course_length": row["course_length"],
                    "course_price": 1000,
                    "institute": institute,
                    "teacher_name": row.get("teacher_name", None),
                    "start_date": row["start_date"],
                    "end_date": row["end_date"],
                    "exam_date": row["exam_date"],
                    "nptel_url": row.get("nptel_url", "") or "",
                },
            )
            course.subjects.add(subject)
            if created:
                added += 1

        self.stdout.write(self.style.SUCCESS(f"Successfully loaded {added} new course(s) from {excel_path.name}."))
