from fastapi import FastAPI,Depends,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from sqlalchemy.orm import Session

from passlib.context import CryptContext

from jose import jwt

from datetime import datetime,timedelta

from database import engine

from database import get_db

from database import Base

from models import Patient

from schemas  import RegisterSchema, LoginSchema

app = FastAPI()

# Enable CORS for frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Route to serve the frontend
@app.get("/", response_class=HTMLResponse)
def read_index():
    try:
        with open("index.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "Frontend index.html not found. Please ensure it is in the root directory."

Base.metadata.create_all(bind= engine)

#  create password hashing object
pwd_context = CryptContext(schemes=["bcrypt"], deprecated = "auto")

#  secret key
SECRET_KEY ="hospital_secret_key"

ALGORITHM = "HS256"

# token expiry time
ACCESS_TOKEN_EXPIRE_MINUTES = 30
#  the JWT access token will remin valid for 30 minutes after it is generated

from datetime import datetime, timedelta, timezone
#  import the tools needed to work with the current date, time, time difference , and the UTC timezone

# create a function to generate a JWT access token
def create_access_token(data: dict):

    # make a copy of the user data (payload)
    # create a copy so we can safely add the expiry time without changing the orignal data
    to_encode = data.copy()

    # calculate the token expiry time
    # current UTC time + token expiry duration (e.g, 30 minutes)

    expire = datetime.now(timezone.utc) + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES)

    #  add the expiry time to the payload
    #  after this time, the token will no longer be valid
    to_encode.update({"exp":expire})

    #  generates the JWT token
    #  the payload is digitally signed using the secret key and algorithm
    token = jwt.encode(to_encode, SECRET_KEY,algorithm=ALGORITHM)

    # return the generated JWT token to the user
    #  this token will be used to access protected APIs
    return token

# register
@app.post("/register")

# create function
def register_user(user:RegisterSchema,db:Session= Depends(get_db)):

    # verify user
    existing_user = db.query(Patient).filter(Patient.username == user.username).first()

    # check user
    if existing_user:

        raise HTTPException(status_code=400, detail="Username already exists")
    
    #  hashed password

    hashed_password = pwd_context.hash(user.password)

    new_user = Patient(

        username= user.username,

        password =hashed_password,

        role = user.role,
        
        patient_name = user.patient_name,

        age = user.age,

        gender = user.gender,

        blood_group = user.blood_group,

        mobile = user.mobile,

        email = user.email
        )
    
#  add user

    db.add(new_user)

    db.commit()

    # refresh the object
    db.refresh(new_user)

    return {"message":"Your user has been created"}

#  create a login endpoint

@app.post("/login")

def login(user:LoginSchema, db:Session = Depends(get_db)):

    existing_user = db.query(Patient).filter(Patient.username == user.username).first()

    #  check username
    if not existing_user:
        # raise exception

        raise HTTPException(status_code=404, detail="User not Found")

        #  verify password

    if not pwd_context.verify(user.password, existing_user.password):

        raise HTTPException(status_code=401, detail="Invalid Password")    

    # create payload
    payload = {"sub" : existing_user.username, "role":existing_user.role}
#  create the payload containing the user's username and role, and this information will be stored indside the
# JWT token

    # generate a JWT access tokrn using the payload
    #  prefix
    access_token = create_access_token(payload)

    # return the generated jWT token,which is used to catch invalid JWT tokens (wrong, expired, modified)
    return {"access_token":access_token,"token_type":"bearer"}
#  this API verifies the user's login credentials, creates a JWT token containing the user's details, and returns
#  the token for accessing protected APIs which we will create later

#  as per day_2
#  import jwt error, which is used to catch invalid JWT tokens  (wrong, expired, modified)

from jose import JWTError

#  import bearer authentication, reads the authorization header(AuthorizationL Bearer Token)
from fastapi.security import HTTPBearer

#  import authorization creadentials, store the token send by the user
from fastapi.security import HTTPAuthorizationCredentials

#  create the bearer object, as it automaticallly extracts (Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXV)
security = HTTPBearer()

# function to verify the JWT token recieved in the Authorization header
def verify_token(credentials: HTTPAuthorizationCredentials= Depends(security)):
    # Depends(security), automatically extracts the token from the request header, while
    # credentials, stores the Authorization header containing the Bearer token 

    try:
        #  try to validate the token

        # decode token
        token = credentials.credentials
        #  extract only the JWT token from the AUthorization header, eg Bearer token <-> token

        payload = jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        #  verify the token using the secret key and algorithm, if valid, extract the user information (payload)
        return payload
    # return the decoded user information stored inside the token

    except JWTError:
        #  execute if the token is invalid, expirered or has been modified

        raise HTTPException(status_code=401, detail="Invalid Token")
    # return an unauthorized access error

#this function extracts the JWT token from the Authorization header, verifies it, and returns the user information if the token is valid. 

#  create a protected API endpoint
@app.get("/protected")

def protected_route(payload: dict = Depends(verify_token)):
    # it allows access only after the JWT token is successfully verified and payload contains the user
    #  information extracted from the token

    #  return response
    return{ "message":"Access Granted","payload":payload}

#  now, go to postman and verify where it means your JWT token is valid, the user vivek123 is authenticated,
#  and the token will expire at the specified time (exp).


# create endpoint for patient profile
@app.get("/profile")

# create function
def get_profile(payload: dict = Depends(verify_token), db: Session = Depends(get_db)):

    # extract the username stored inside the JWT
    username = payload["sub"]

    #  verify user, find the logged-in user's record
    existing_user = db.query(Patient).filter(Patient.username== username).first()

    # check user
    if not existing_user:

    # raise exception
     raise HTTPException(status_code=404, detail="User not Found")

    # return response, user detail
    return {
        "id" : existing_user.id,

        "username" : existing_user.username,

        "role" : existing_user.role,

        "patient_name" : existing_user.patient_name,

        "age": existing_user.age,

        "gender":existing_user.gender,

        "blood_group" : existing_user.blood_group,

        "mobile" : existing_user.mobile,

        "email" : existing_user.email
    }

# /protected only verifies the JWT token, whereas/profile also needs to query the database,
#  so it requres db:Session = Depends(get_db)

from schemas import UpdateProfileSchema

# create endpoint for updating profile
@app.put("/update_profile")

# create function
def update_profile(updated_user: UpdateProfileSchema,payload: dict=Depends(verify_token),db:Session=Depends(get_db)):

    # extract the  username stored inside the JWT
    username = payload["sub"]

    # verify user, find the logged-in user's record
    existing_user = db.query(Patient).filter(Patient.username== username).first()

    #  check user
    if not existing_user:

        # raise exception
        raise HTTPException(status_code=404, detail="User not Found")
    
    #  update patient name

    existing_user.patient_name = updated_user.patient_name

    existing_user.age = updated_user.age

    existing_user.gender = updated_user.gender

    existing_user.blood_group = updated_user.blood_group

    existing_user.mobile = updated_user.mobile

    existing_user.email = updated_user.email

    db.commit()

    db.refresh(existing_user)

    return {"message":"Profile Updated Successfully"}

#  as per day 3 
# uploading a file

# import Upload File

from fastapi import UploadFile

#  import File
from fastapi import File

#  import os
import os

os.makedirs("uploads",exist_ok=True)

# create the uploads folder if it doesn't exists, and do nothing if the folder already exists
@app.post("/upload_report")

def upload_report(file:UploadFile=File(...),payload:dict=Depends(verify_token)):
# here, UploadFile specifies, what kind of data am i expecting (ans is a file, and it can be of anytype) 
#  File(...) specifies, what kind of data am i expecting (ans is a file, and it can be of anytype)
# verify_token() checks the user's JWT token before allowing to upload the file

    file_path = f"uploads/{file.filename}"
    # create the location where you want to save the uploaded file
    # now,suppose the uploaded file is blood_report.pdf then file_path becomes uploads/blood_report/pdf

    with open(file_path,"wb") as saved_file:
        #wb stands for wrtie binary where the file is converted in binary form and then the python coverts back it to its orignal form.
        # when the user uploads a file, it is in FastAPI's memory (RAM)
        # it creates a new blank file, copies the uploaded file data from FastAPI's memory into it,
        # and saves it permamently  in the uploads folder
       
       saved_file.write(file.file.read())

    # extract username
    username = payload["sub"]

    #  return a success message and the uploaded file name
    return {"message":"Medical Report Uploaded Successfully","filename":file.filename,"uploaded_by":username}

# this API first verifies the user's jWt tken, then uploads the medical report and saves it in the uploads folder
