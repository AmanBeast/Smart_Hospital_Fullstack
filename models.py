from database import Base

from sqlalchemy import Integer,String,Column


#  creating hospital_users table
#  create a class named patient that define s the structure of the hospital_users table
class Patient(Base):

    # table name
    __tablename__ = "hospital_users"

    #  primary key
    id = Column(Integer,primary_key=True, index=True)
    # index = True creates a database index that speeds up searching and retrieving records from that column
    
    # user name
    username = Column(String,unique=True ,nullable=False)

    # password
    password = Column(String,nullable=False)

    # role
    role = Column(String,nullable=False)

    # patient full name
    patient_name = Column(String,nullable=False)

    # patient age
    age = Column(Integer)

    # gender 
    gender = Column(String)

    # Blood group of the patient 
    blood_group = Column(String)

    # mobile number
    mobile = Column(String)

    # email address
    email = Column(String)
     
    
