#  import crrate_enngine to establish database connection
from sqlalchemy import create_engine

# sessionmaker to create database sessions
from sqlalchemy.orm import sessionmaker

# import declarative_base to create table structure in models
from sqlalchemy.orm import declarative_base

# database connection string
DATABASE_URL = "postgresql://postgres:Aman123456@localhost/hospital_db_new"

# create database engine
engine = create_engine(DATABASE_URL)

#  create sessions
SessionLocal = sessionmaker(bind = engine)

# create base class
Base =declarative_base()
#  create sessions

def get_db():

    # create database session
    db= SessionLocal()

    try:

        # use database session
        yield db

    finally:

        # close database session
        db.close()    

