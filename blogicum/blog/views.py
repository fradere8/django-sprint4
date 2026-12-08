from datetime import datetime

from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from blog.models import Category, Post


def index(request):
    template = 'blog/index.html'
    post_list = get_filtered_posts()[:5]
    return render(request, template, {'post_list': post_list})


def post_detail(request, id):
    template = 'blog/detail.html'
    post = get_object_or_404(
        get_filtered_posts(),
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
    post_list = Post.objects.select_related(
        'author',
        'location',
        'category',
        'advertisement'
    ).filter(
        category=category,
        is_published=True,
        pub_date__lte=datetime.now()
    )
    context = {
        'post_list': post_list,
        'category': category
    }
    return render(request, template, context)


def get_filtered_posts():
    post_list = Post.objects.select_related(
        'author',
        'location',
        'category',
        'advertisement'
    ).filter(
        pub_date__lte=timezone.now(),
        is_published=True,
        category__is_published=True
    )
    return post_list

