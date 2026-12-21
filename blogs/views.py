from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def index(request):
    posts = BlogPost.objects.select_related("owner").order_by("-date_added", "-pk")
    return render(request, "index.html", {"posts": posts})


def post(request, post_id):
    return render(
        request, "post.html", {"post": get_object_or_404(BlogPost, pk=post_id)}
    )


def post_form(request, instance=None):
    form = BlogPostForm(
        request.POST if request.method == "POST" else None, instance=instance
    )
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.owner = request.user
        item.save()
        return redirect("blogs:index")
    return render(
        request,
        "form.html",
        {
            "form": form,
            "title": "Изменить публикацию" if instance else "Новая публикация",
        },
    )


@login_required
def new_post(request):
    return post_form(request)


@login_required
def edit_post(request, post_id):
    return post_form(
        request, get_object_or_404(BlogPost, pk=post_id, owner=request.user)
    )
