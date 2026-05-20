from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import razorpay
import json
import os
from datetime import datetime

app = FastAPI()

# =========================
# CORS
# =========================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# RAZORPAY KEYS
# =========================

RAZORPAY_KEY_ID = "rzp_live_Sr6iSt7ropBcyc"

RAZORPAY_KEY_SECRET = "HEZkhY2Pvc0YP9EW9bWUSb6G"

client = razorpay.Client(
    auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET)
)

# =========================
# USER MODEL
# =========================

class UserData(BaseModel):

    name: str
    number: str
    trial: bool = False
    payment_id: str = ""
    date: str = ""

# =========================
# LOAD USERS
# =========================

if os.path.exists("users.json"):

    with open("users.json", "r") as file:

        try:
            users = json.load(file)

        except:
            users = []

else:

    users = []

# =========================
# CREATE ORDER API
# =========================

@app.get("/create-order")
def create_order():

    order_amount = 100 # ₹1

    order_currency = "INR"

    payment_order = client.order.create({

        "amount": order_amount,

        "currency": order_currency,

        "payment_capture": 1

    })

    return {

        "key": RAZORPAY_KEY_ID,

        "order": payment_order

    }

# =========================
# SAVE USER API
# =========================

@app.post("/save-user")
async def save_user(user: UserData):

    data = user.dict()

    updated = False

    # SAME MOBILE CHECK

    for old_user in users:

        if old_user.get("number") == data["number"]:

            old_user["name"] = data["name"]

            old_user["trial"] = data.get("trial")

            old_user["payment_id"] = data.get("payment_id")

            old_user["date"] = str(datetime.now())

            updated = True

            break

    # NEW USER

    if not updated:

        data["date"] = str(datetime.now())

        users.append(data)

    # SAVE JSON FILE

    with open("users.json", "w") as file:

        json.dump(users, file, indent=4)

    return {

        "message": "User Saved"

    }

# =========================
# GET USERS API
# =========================

@app.get("/users")
def get_users():

    return users