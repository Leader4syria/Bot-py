from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import DATABASE_NAME

engine = create_engine(f'sqlite:///{DATABASE_NAME}')
Session = sessionmaker(bind=engine)

def get_session():
    """Provides a transactional scope around a series of operations."""
    return Session()
