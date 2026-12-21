from django.contrib import admin

from .models import Course, Discussion, Institute, Review, Subject


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("course_name", "institute", "teacher_name", "course_price", "start_date", "exam_date")
    search_fields = ("course_name", "teacher_name", "cid")
    list_filter = ("institute", "subjects")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("course", "user", "rating", "created_at")
    list_filter = ("rating",)


@admin.register(Discussion)
class DiscussionAdmin(admin.ModelAdmin):
    list_display = ("course", "user", "created_at")


admin.site.register(Subject)
admin.site.register(Institute)
