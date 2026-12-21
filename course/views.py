from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DiscussionForm, LoginForm, ReviewForm, SignUpForm
from .models import Course, Subject


def home(request):
    subjects = Subject.objects.all().order_by("name")
    featured_courses = (
        Course.objects.select_related("institute")
        .prefetch_related("subjects")
        .annotate(avg_rating=Avg("reviews__rating"))
        .order_by("course_name")[:6]
    )
    return render(
        request,
        "home.html",
        {
            "subjects": subjects,
            "featured_courses": featured_courses,
            "total_courses": Course.objects.count(),
            "total_subjects": subjects.count(),
        },
    )


def search(request):
    query = request.GET.get("query", "").strip()
    mode = request.GET.get("mode", "text")
    if mode not in {"text", "subject", "institution"}:
        mode = "text"

    courses = Course.objects.select_related("institute").prefetch_related("subjects").annotate(
        avg_rating=Avg("reviews__rating")
    )

    if query:
        if mode == "subject":
            courses = courses.filter(subjects__name__icontains=query).distinct()
        elif mode == "institution":
            courses = courses.filter(institute__name__icontains=query).distinct()
        else:
            courses = courses.filter(course_name__icontains=query).distinct()
    else:
        courses = courses.order_by("course_name")[:20]

    context = {
        "query": query,
        "courses": courses,
        "mode": mode,
    }
    return render(request, "search.html", context)


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created! Welcome to EduReview.")
            return redirect("home")
    else:
        form = SignUpForm()
    return render(request, "signup.html", {"form": form})


def user_login(request):
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect("home")
    else:
        form = LoginForm()
    return render(request, "login.html", {"form": form})


@login_required
def logout_view(request):
    logout(request)
    return redirect("home")


def course_detail(request, course_name):
    course = get_object_or_404(
        Course.objects.select_related("institute").prefetch_related("subjects"),
        course_name=course_name,
    )
    reviews = course.reviews.select_related("user").order_by("-created_at")
    discussions = course.discussions.order_by("-created_at")

    review_form = ReviewForm()
    discussion_form = DiscussionForm()

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"/login/?next={request.path}")

        if "review" in request.POST:
            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                review = review_form.save(commit=False)
                review.user = request.user
                review.course = course
                review.save()
                messages.success(request, "Your review has been posted.")
                return redirect("course_detail", course_name=course.course_name)

        elif "discussion" in request.POST:
            discussion_form = DiscussionForm(request.POST)
            if discussion_form.is_valid():
                discussion = discussion_form.save(commit=False)
                discussion.user = request.user.username
                discussion.course = course
                discussion.save()
                messages.success(request, "Your comment has been added to the discussion.")
                return redirect("course_detail", course_name=course.course_name)

    average_rating = reviews.aggregate(Avg("rating"))["rating__avg"]

    context = {
        "course": course,
        "reviews": reviews,
        "discussions": discussions,
        "review_form": review_form,
        "discussion_form": discussion_form,
        "average_rating": average_rating,
    }
    return render(request, "course_detail.html", context)
