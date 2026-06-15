from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    ForeignKey
)
from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
    relationship
)

app = FastAPI()

engine = create_engine(
    "sqlite:///data.db"
)

Base = declarative_base()

Session = sessionmaker(
    bind=engine
)

db = Session()


class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True
    )

    username = Column(
        String
    )

    posts = relationship(
        "Post",
        back_populates="owner"
    )


class Post(Base):
    __tablename__ = "posts"

    id = Column(
        Integer,
        primary_key=True
    )

    title = Column(
        String
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id")
    )

    owner = relationship(
        "User",
        back_populates="posts"
    )


Base.metadata.create_all(
    bind=engine
)


class UserData(BaseModel):
    username: str


class PostData(BaseModel):
    title: str
    user_id: int


@app.post("/create-user")
def create_user(user: UserData):

    new_user = User(
        username=user.username
    )

    db.add(new_user)
    db.commit()

    return {
        "message": "User Created"
    }


@app.post("/create-post")
def create_post(post: PostData):

    new_post = Post(
        title=post.title,
        user_id=post.user_id
    )

    db.add(new_post)
    db.commit()

    return {
        "message": "Post Created"
    }


@app.get("/users")
def read_users():

    users = db.query(
        User
    ).all()

    result = []

    for user in users:

        posts = []

        for post in user.posts:

            posts.append(
                post.title
            )

        result.append(
            {
                "username": user.username,
                "posts": posts
            }
        )

    return result