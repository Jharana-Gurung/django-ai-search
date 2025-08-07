from pydantic import BaseModel, Field


class TagSchema(BaseModel):
    name: str | None = Field(
        description="The name of the tag associated with the blog post."
    )
