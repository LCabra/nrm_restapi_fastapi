from sqlmodel import SQLModel, create_engine, Session

SQLALCHEMY_DATABASE_URL = 'postgresql://postgres:zuzuna02@localhost/fastapi'

engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True)


def get_session():
    with Session(engine) as session:
        yield session


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)