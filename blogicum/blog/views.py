from datetime import datetime

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from blog.models import Category, Post, User

from .forms import PostForm, ProfileForm


def index(request):
    template = 'blog/index.html'
    post_list = get_filtered_posts()
    page_obj = paginate_posts(request, post_list)
    context = {'page_obj': page_obj}
    return render(request, template, context)


def post_detail(request, id):
    template = 'blog/detail.html'
    post = get_object_or_404(
        get_filtered_posts(request.user),
        pk=id
    )
    return render(request, template, {'post': post})


def category_posts(request, category_slug):
    template = 'blog/category.html'
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True
    )
    post_list = get_filtered_posts().filter(category=category)
    page_obj = paginate_posts(request, post_list)
    context = {
        'category': category,
        'page_obj': page_obj
    }
    return render(request, template, context)


def get_filtered_posts(user=None):
    visible = Q(
        pub_date__lte=timezone.now(),
        is_published=True,
        category__is_published=True,
    )

    if user is not None and user.is_authenticated:
        visible = visible | Q(author=user)

    return Post.objects.select_related(
        'author', 'location', 'category', 'advertisement',
    ).filter(visible)


def paginate_posts(request, posts):
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def profile_view(request, username):
    template = 'blog/profile.html'
    profile = get_object_or_404(User, username=username)
    posts = get_filtered_posts(request.user).filter(author=profile)
    page_obj = paginate_posts(request, posts)
    context = {'profile': profile, 'page_obj': page_obj}
    return render(request, template, context)


@login_required
def edit_profile(request):
    instance = request.user

    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=instance)
    else:
        form = ProfileForm(instance=instance)

    context = {'form': form}

    if form.is_valid():
        profile = form.save()
        return redirect('blog:profile', username=profile.username)

    return render(request, 'blog/user.html', context)


@login_required
def post_form(request, post_id=None):
    if post_id is None:
        instance = None
    else:
        instance = get_object_or_404(Post, pk=post_id)
        if instance.author_id != request.user.pk:
            return redirect('blog:post_detail', id=post_id)

    if request.method == 'POST':
        form = PostForm(
            request.POST,
            files=request.FILES,
            instance=instance,
        )
    else:
        form = PostForm(instance=instance)

    if form.is_valid():
        if instance is None:
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('blog:profile', username=request.user.username)

        post = form.save()
        return redirect('blog:post_detail', id=post.pk)

    return render(request, 'blog/create.html', {'form': form})