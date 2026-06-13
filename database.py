

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-e3d12f185da44062b3f50ec53bd4fad4-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEzMzEzNTYsInAiOnsicm9hIjp7Im5zIjpbIjAxOWViZjlmLTYwMDEtNzI3Zi1iMjNlLTFlOThhMzJkOGFmMiJdfSwicnciOnsibnMiOlsiMDE5ZWJmOWYtNjAwMS03MjdmLWIyM2UtMWU5OGEzMmQ4YWYyIl19fSwicmlkIjoiZjM1NGIxZDktMWMyOC00OWMxLWIxZjktY2Q4ZDdiYmNhOTdlIn0.UBoCQfh_fZPFBX7Qcxd72Cm2tgmIXnCLRtbVh_RXZywqWdwNweAEv4fIhJn7n72EN5uM4vVNp6_xBC3jRy3VDg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

