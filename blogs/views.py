from django.shortcuts import render
from django.core.paginator import Paginator
from .models import Post

def post_list(request):

    query_params = request.GET.get("query", "")
    if query_params:
        posts = Post.objects.filter(title__icontains=query_params).prefetch_related('tags')
    else:
        posts = Post.objects.all().prefetch_related('tags')

    # Fetch from user request:
    page_number = request.GET.get("page", 1)

    template_name = "blogs/index.html"

    paginator = Paginator(posts, 2)  # Show 2 blogs per page
    page_obj = paginator.get_page(page_number)
    context = {
        "posts": page_obj,
        "paginator": paginator,
        "page_obj": page_obj,
        "is_paginated": page_obj.has_other_pages(),
    }
    return render(request, template_name, context)