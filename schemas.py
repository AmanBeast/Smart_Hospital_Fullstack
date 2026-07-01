from pydantic import BaseModel

#  Registration schema

class RegisterSchema(BaseModel):

    username : str

    password : str

    role : str

    patient_name : str

    age : int

    gender : str

    blood_group : str

    mobile : str

    email : str

class LoginSchema(BaseModel):

    username : str

    password : str    

#  as per day 2
# Profile Update Schema
class UpdateProfileSchema(BaseModel):

    patient_name : str

    age : int

    gender : str

    blood_group : str

    mobile : str

    email : str    