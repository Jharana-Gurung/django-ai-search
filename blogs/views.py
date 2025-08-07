from django.shortcuts import render
from django.core.paginator import Paginator
from .models import Post
from .schemas import TagSchema
from langchain_google_genai import ChatGoogleGenerativeAI

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
    max_tokens=None,
    timeout=None,
    max_retries=2,
    # other params...
)


def ai_tag_search(query: str) -> str | None:
    # When we want to get the tags in array.
    available_tags = list(Post.objects.values_list("tags__name", flat=True).distinct())
    print(f"Available tags: {available_tags}")

    prompt = f"""
    You are an AI assistant that helps users find relevant tags for their blog posts.
    The user provided this query: {query}, 
    suggest a relevant tag from the following list:
    {available_tags}
    """

    structured_llm = llm.with_structured_output(TagSchema)
    response = structured_llm.invoke(prompt)
    print(f"AI response: {response}")
    return response.name  # type: ignore


def post_list(request):
    query = request.GET.get("query", "")
    if query:
        tag = ai_tag_search(query)
        print(f"AI suggested tag: {tag}")
        if tag:
            posts = Post.objects.filter(tags__name__icontains=tag).prefetch_related(
                "tags"
            )
    else:
        posts = Post.objects.all().prefetch_related("tags")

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
