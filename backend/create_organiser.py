import getpass
import os
from app.database import Database
from app.auth import Credentials, initialize_auth, create_user
db=Database(os.getenv("ABHAYAM_DB","abhayam.sqlite"))
db.initialize();initialize_auth(db)
data=Credentials(username=input("Organiser username: "),password=getpass.getpass("Password (12+ characters): "))
print(create_user(db,data,"organiser"))
