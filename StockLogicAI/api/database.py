import os
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv("DB_PATH", "sqlite:///data/analytics.db")

# Ensure the data directory exists
db_file = DB_PATH.replace("sqlite:///", "")
if db_file and not os.path.exists(os.path.dirname(db_file)):
    os.makedirs(os.path.dirname(db_file), exist_ok=True)

engine = create_engine(DB_PATH, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class QueryLog(Base):
    __tablename__ = "query_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    user_query = Column(Text, index=True)
    generated_answer = Column(Text)
    retrieved_context_snippets = Column(Text) # JSON string of context snippets
    confidence_score = Column(String(50)) # Optional, e.g. "High", "Medium", "Low" or numerical
    session_id = Column(String(100), index=True, nullable=True)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
