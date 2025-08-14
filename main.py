# from fastapi import FastAPI, Form, UploadFile, File, Request
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse, HTMLResponse
# from fastapi.staticfiles import StaticFiles
# from pydantic import BaseModel, EmailStr
# import pandas as pd
# import psycopg2
# import uuid
# import os
# import pytesseract
# from pdfminer.high_level import extract_text
# from PIL import Image
# import io
# import re
# import bcrypt
# import fitz
# import spacy
# import tensorflow as tf
# from fuzzywuzzy import fuzz
# import numpy as np

# MODEL_PATH = "keras_model.h5"
# LABELS_PATH = "labels.txt"
# nlp = spacy.load("en_core_web_sm")

# app = FastAPI()

# app.add_middleware(
#     CORSMiddleware,
#     allow_credentials=True,
#     allow_origins=["*"],
#     allow_methods=["*"],
#     allow_headers=["*"]
# )

# app.mount("/static", StaticFiles(directory="."), name="static")

# # Database connections
# conn_user = psycopg2.connect(
#     dbname="userdb",
#     user="tanushzutshi",
#     password="tan2701",
#     host="localhost",
#     port="5432"
# )
# conn_client = psycopg2.connect(
#     dbname="clientdb",
#     user="tanushzutshi",
#     password="tan2701",
#     host="localhost",
#     port="5432"
# )
# cur_user = conn_user.cursor()
# cur_client = conn_client.cursor()

# cur_client.execute("SET search_path TO public, wells_fargo, bank_of_america, chase, msu_fcu, goldman_sachs")

# # HTML pages
# @app.get("/", response_class=HTMLResponse)
# def home():
#     with open("login_page.html") as f:
#         return HTMLResponse(content=f.read())

# @app.get("/login_page.html", response_class=HTMLResponse)
# def login_page():
#     with open("login_page.html") as f:
#         return HTMLResponse(content=f.read())

# @app.get("/register_page.html", response_class=HTMLResponse)
# def register_page():
#     with open("register_page.html") as f:
#         return HTMLResponse(content=f.read())

# @app.get("/upload.html", response_class=HTMLResponse)
# def upload_page():
#     with open("upload.html") as f:
#         return HTMLResponse(content=f.read())

# class RegisterRequest(BaseModel):
#     username: str
#     email: EmailStr
#     password: str
#     confirmPassword: str
#     company: str = None

# @app.post("/register")
# def register(data: RegisterRequest):
#     if data.password != data.confirmPassword:
#         return JSONResponse(content={"success": False, "message": "Passwords do not match"}, status_code=400)

#     hashed_pw = bcrypt.hashpw(data.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

#     try:
#         cur_user.execute(
#             "INSERT INTO users (username, password, email, company) VALUES (%s, %s, %s, %s)",
#             (data.username, hashed_pw, data.email, data.company)
#         )
#         conn_user.commit()
#         return {"success": True}
#     except psycopg2.Error as e:
#         conn_user.rollback()
#         return JSONResponse(content={"success": False, "message": str(e)}, status_code=500)

# class LoginRequest(BaseModel):
#     username: str
#     password: str

# @app.post("/login")
# def login(data: LoginRequest):
#     cur_user.execute("SELECT password FROM users WHERE username = %s", (data.username,))
#     row = cur_user.fetchone()
#     if row and bcrypt.checkpw(data.password.encode('utf-8'), row[0].encode('utf-8')):
#         return {"success": True}
#     return JSONResponse(content={"success": False}, status_code=401)

# # --------- UPLOAD + EXTRACTION ---------
# def extract_text_from_file(file_path: str) -> str:
#     # print(file_path)
#     if file_path.lower().endswith(".pdf"):
#         extract_text(file_path)
#         return extract_text(file_path)
#     elif file_path.lower().endswith((".png", ".jpg", ".jpeg")):
#         with Image.open(file_path) as image:
#             return pytesseract.image_to_string(image)
#     elif file_path.lower().endswith(".xlsx"):
#         try:
#             df = pd.read_excel(file_path)
#             return df.to_string(index=False)
#         except Exception as e:
#             return f"Error reading Excel: {str(e)}"
#     elif file_path.lower().endswith(".csv"):
#         try:
#             df = pd.read_csv(file_path)
#             return df.to_string(index=False)
#         except Exception as e:
#             return f"Error reading CSV: {str(e)}"
#     elif file_path.lower().endswith(".xml"):
#         try:
#             import xml.dom.minidom
#             with open(file_path, "r", encoding = "utf-8") as f:
#                 content = f.read()
#                 return xml.dom.minidom.parseString(content).toprettyxml()
#         except Exception as e:
#             return f"Error reading XML: {str(e)}"
#     elif file_path.lower().endswith(".js"):
#         try:
#             with open(file_path, "r", encoding="utf-8") as f:
#                 return f.read()
#         except Exception as e:
#             return f"Error reading JS: {str(e)}"
#     elif file_path.lower().endswith(".json"):
#         try:
#             import json
#             with open(file_path, "r", encoding="utf-8") as f:
#                 parsed = json.load(f)
#                 return json.dumps(parsed, indent=2)
#         except Exception as e:
#             return f"Error reading JSON: {str(e)}"
#     else:
#         with open(file_path, "r") as f:
#             return f.read()


# def extract_fields(form: str, text: str) -> dict:
#     fields = {}
#     #Common fields
#     first_name = re.search(r"First Name[:\-]?\s*([A-Za-z]+)", text, re.IGNORECASE)
#     last_name = re.search(r"Last Name[:\-]?\s*([A-Za-z]+)", text, re.IGNORECASE)
#     phone = re.search(r"Phone Number[:\-]?\s*([\d\-\(\) ]{7,})", text, re.IGNORECASE)
#     email = re.search(r"Email Address[:\-]?\s*([\w\.-]+@[\w\.-]+\.\w+)", text, re.IGNORECASE)

#     if first_name:
#         fields["First Name"] = first_name.group(1)
#     if last_name:
#         fields["Last Name"] = last_name.group(1)
#     if phone:
#         fields["Phone Number"] = phone.group(1)
#     if email:
#         fields["Email Address"] = email.group(1)
#     #form specific 
#     if form == "Account Opening":
#         account_type = re.search(r"Account Type[:\-]?\s*(\w+)", text, re.IGNORECASE)
#         initial_deposit = re.search(r"Initial Deposit[:\-]?\s*\$?([\d,\.]+)", text, re.IGNORECASE)
#         if account_type:
#             fields["Account Type"] = account_type.group(1)
#         if initial_deposit:
#             fields["Initial Deposit"] = f"${initial_deposit.group(1)}"

#     elif form == "Loan Application":
#         loan_amount = re.search(r"Loan Amount[:\-]?\s*\$?([\d,\.]+)", text, re.IGNORECASE)
#         term = re.search(r"Term[:\-]?\s*([\w\s]+)", text, re.IGNORECASE)
#         if loan_amount:
#             fields["Loan Amount"] = f"${loan_amount.group(1)}"
#         if term:
#             fields["Term"] = term.group(1)

#     elif form == "KYC Form":
#         id_type = re.search(r"ID Type[:\-]?\s*(\w+)", text, re.IGNORECASE)
#         id_number = re.search(r"ID Number[:\-]?\s*([\w\d]+)", text, re.IGNORECASE)
#         if id_type:
#             fields["ID Type"] = id_type.group(1)
#         if id_number:
#             fields["ID Number"] = id_number.group(1)

#     elif form == "Insurance Claim":
#         claim_number = re.search(r"Claim Number[:\-]?\s*([\w\d]+)", text, re.IGNORECASE)
#         incident_date = re.search(r"Incident Date[:\-]?\s*([\d\-\/]+)", text, re.IGNORECASE)
#         if claim_number:
#             fields["Claim Number"] = claim_number.group(1)
#         if incident_date:
#             fields["Incident Date"] = incident_date.group(1)

#     return fields

# @app.post("/upload")
# async def upload_file(
#     client: str = Form(...),
#     formType: str = Form(...),
#     file: UploadFile = File(...)
# ):
#     try:
#         os.makedirs("uploads", exist_ok=True)
#         save_path = os.path.join("uploads", file.filename)
#         with open(save_path, "wb") as f:
#             f.write(await file.read())

#         schema = client.lower().replace(" ", "_")
#         table_map = {
#             "Account Opening": "account_opening_forms",
#             "Loan Application": "loan_applications",
#             "KYC Form": "kyc_forms",
#             "Insurance Claim": "insurance_claims"
#         }
#         table_name = table_map.get(formType)
#         if not table_name:
#             return JSONResponse(content={"success": False, "error": "Invalid form type"}, status_code=400)

#         cur_client.execute(
#             f"INSERT INTO {schema}.files (filename, uploader, form_type) VALUES (%s, %s, %s) RETURNING file_id",
#             (file.filename, "test_user", formType)
#         )
#         file_id = cur_client.fetchone()[0]
#         conn_client.commit()

#         text = extract_text_from_file(save_path)
#         print("Extracted Text:", text)  # Debug

#         fields = extract_fields(formType, text)
#         print("Extracted Fields:", fields)  # Debug

#         return {
#             "success": True,
#             "file_id": str(file_id),
#             "client": client,
#             "formType": formType,
#             "fields": fields
#         }

#     except Exception as e:
#         return JSONResponse(content={"success": False, "error": str(e)}, status_code=500)


# @app.get("/extraction.html", response_class=HTMLResponse)
# def extraction_page():
#     with open("extraction.html") as f:
#         return HTMLResponse(content=f.read())


# def load_teachable_model(model_path=MODEL_PATH, labels_path=LABELS_PATH):
#     model = tf.keras.models.load_model(model_path)
#     with open(labels_path, "r") as f:
#         labels = [line.strip() for line in f.readlines()]
#     return model, labels

# def classify_bank_logo(pil_img, model, labels, threshold=0.80):
#     img = pil_img.resize((224, 224)).convert("RGB")
#     img_array = np.expand_dims(np.array(img) / 255.0, axis=0)
#     prediction = model.predict(img_array)[0]
#     best_idx = np.argmax(prediction)
#     confidence = prediction[best_idx]
#     if confidence >= threshold:
#         return labels[best_idx], confidence
#     return None, None

# def extract_text_from_image(img):
#     config = "--psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
#     return pytesseract.image_to_string(img, config=config).lower()

# def extract_text_from_pdf_lower(pdf_path):
#     doc = fitz.open(pdf_path)
#     return "\n".join([page.get_text().lower() for page in doc])

# def extract_images_from_pdf(pdf_path):
#     doc = fitz.open(pdf_path)
#     images = []
#     for page in doc:
#         for img in page.get_images(full=True):
#             base_image = doc.extract_image(img[0])
#             img_bytes = base_image["image"]
#             image = Image.open(io.BytesIO(img_bytes))
#             images.append(image)
#     return images

# def extract_bank_names(text):
#     potential_names = set()
#     doc = nlp(text)
#     for ent in doc.ents:
#         if ent.label_ == "ORG" and any(w in ent.text.lower() for w in ["bank", "credit union", "association", "trust"]):
#             potential_names.add(ent.text.lower())
#     return list({name.title() for name in potential_names})

# @app.post("/validate_bank")
# async def validate_bank(file: UploadFile = File(...)):
#     try:
#         ext = os.path.splitext(file.filename)[-1].lower()
#         contents = await file.read()
#         path = os.path.join("uploads", file.filename)
#         with open(path, "wb") as f:
#             f.write(contents)

#         full_text = ""
#         images = []

#         if ext == ".pdf":
#             full_text = extract_text_from_pdf_lower(path)
#             images = extract_images_from_pdf(path)
#         elif ext in [".png", ".jpg", ".jpeg"]:
#             images = [Image.open(io.BytesIO(contents))]
#         else:
#             return {"success": False, "error": "Unsupported file type for bank validation."}

#         for img in images:
#             full_text += "\n" + extract_text_from_image(img)

#         bank_names = extract_bank_names(full_text)

#         try:
#             model, labels = load_teachable_model()
#             for img in images:
#                 name, conf = classify_bank_logo(img, model, labels)
#                 if name and name not in bank_names:
#                     bank_names.append(name)
#                     break
#         except Exception as e:
#             print(f"⚠️ Logo classification failed: {e}")

#         unique_names = []
#         for name in bank_names:
#             if not any(fuzz.ratio(name, exist) > 90 for exist in unique_names):
#                 unique_names.append(name)

#         return {"success": True, "bank_names": unique_names}

#     except Exception as e:
#         return JSONResponse(status_code=500, content={"success": False, "error": str(e)})




# ----------------------------------------------------------
# ----------------------------------------------------------
# ----------------------------------------------------------
# ----------------------TEST 2------------------------------


# from fastapi import FastAPI, Form, UploadFile, File, Request
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse, HTMLResponse
# from fastapi.staticfiles import StaticFiles
# from pydantic import BaseModel, EmailStr
# import pandas as pd
# import psycopg2
# import uuid
# import os
# import pytesseract
# from pdfminer.high_level import extract_text
# from PIL import Image
# import io
# import re
# import bcrypt
# import fitz
# import tensorflow as tf
# from fuzzywuzzy import fuzz
# import spacy
# import numpy as np
# from llama_cpp import Llama
# import magic
# import json

# app = FastAPI()

# app.add_middleware(CORSMiddleware, allow_credentials=True, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
# app.mount("/static", StaticFiles(directory="."), name="static")

# conn_user = psycopg2.connect(dbname="userdb", user="tanushzutshi", password="tan2701", host="localhost", port="5432")
# conn_client = psycopg2.connect(dbname="clientdb", user="tanushzutshi", password="tan2701", host="localhost", port="5432")
# cur_user = conn_user.cursor()
# cur_client = conn_client.cursor()
# cur_client.execute("SET search_path TO public, wells_fargo, bank_of_america, chase, msu_fcu, goldman_sachs")

# @app.get("/", response_class=HTMLResponse)
# def home(): return open("login_page.html").read()

# @app.get("/login_page.html", response_class=HTMLResponse)
# def login_page(): return open("login_page.html").read()

# @app.get("/register_page.html", response_class=HTMLResponse)
# def register_page(): return open("register_page.html").read()

# @app.get("/upload.html", response_class=HTMLResponse)
# def upload_page(): return open("upload.html").read()

# @app.get("/extraction.html", response_class=HTMLResponse)
# def extraction_page(): return open("extraction.html").read()

# class RegisterRequest(BaseModel):
#     username: str
#     email: EmailStr
#     password: str
#     confirmPassword: str
#     company: str = None

# class LoginRequest(BaseModel):
#     username: str
#     password: str

# @app.post("/register")
# def register(data: RegisterRequest):
#     if data.password != data.confirmPassword:
#         return JSONResponse(content={"success": False, "message": "Passwords do not match"}, status_code=400)
#     hashed_pw = bcrypt.hashpw(data.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
#     try:
#         cur_user.execute("INSERT INTO users (username, password, email, company) VALUES (%s, %s, %s, %s)", (data.username, hashed_pw, data.email, data.company))
#         conn_user.commit()
#         return {"success": True}
#     except psycopg2.Error as e:
#         conn_user.rollback()
#         return JSONResponse(content={"success": False, "message": str(e)}, status_code=500)

# @app.post("/login")
# def login(data: LoginRequest):
#     cur_user.execute("SELECT password FROM users WHERE username = %s", (data.username,))
#     row = cur_user.fetchone()
#     if row and bcrypt.checkpw(data.password.encode('utf-8'), row[0].encode('utf-8')):
#         return {"success": True}
#     return JSONResponse(content={"success": False}, status_code=401)

# # ------------------- Field Extraction Using Phi-2 -------------------
# MODEL_NAME = "/Users/tanushzutshi/Downloads/phi-2.Q3_K_M.gguf"
# llm = Llama(model_path=MODEL_NAME, n_ctx=2048, n_threads=6)

# def detect_file_type(file_path):
#     mime = magic.from_file(file_path, mime=True)
#     if file_path.endswith('.json'): return 'json'
#     elif 'pdf' in mime: return 'pdf'
#     elif 'spreadsheet' in mime or file_path.endswith(('.xls', '.xlsx')): return 'excel'
#     elif 'csv' in mime: return 'csv'
#     elif 'image' in mime or file_path.endswith(('.png', '.jpg', '.jpeg')): return 'image'
#     else: return 'unknown'

# def extract_text_from_pdf(pdf_path):
#     doc = fitz.open(pdf_path)
#     text = ""
#     for page in doc:
#         if page.get_text().strip(): text += page.get_text()
#         else:
#             pix = page.get_pixmap(dpi=300)
#             img = Image.open(io.BytesIO(pix.tobytes("png")))
#             text += pytesseract.image_to_string(img)
#     return text

# def extract_text_from_excel(path): return pd.read_excel(path).astype(str).to_string(index=False)
# def extract_text_from_csv(path): return pd.read_csv(path).astype(str).to_string(index=False)
# def extract_text_from_image(path): return pytesseract.image_to_string(Image.open(path))
# def extract_text_from_json(path): return json.dumps(json.load(open(path)), indent=2)

# def get_target_fields(form_type):
#     base = ["First Name", "Last Name", "Email", "Phone Number"]
#     extra = {
#         "Account Opening": ["Account Type"],
#         "Loan Application": ["Loan Amount", "Term"],
#         "KYC Form": ["ID Type", "ID Number"],
#         "Insurance Claim": ["Claim Number", "Incident Date"]
#     }
#     return base + extra.get(form_type, [])

# def extract_fields_with_phi(text, fields):
#     prompt = f"Extract the following fields ONLY from the text below. Output JSON ONLY with these exact keys.\n\nFields: {', '.join(fields)}\n\nText:\n{text.strip()[:1500]}\n\nJSON:"
#     output = llm(prompt, max_tokens=512)["choices"][0]["text"]
#     try:
#         return json.loads(output[output.find("{"):output.rfind("}")+1])
#     except: return {}

# @app.post("/upload")
# async def upload_file(client: str = Form(...), formType: str = Form(...), file: UploadFile = File(...)):
#     try:
#         os.makedirs("uploads", exist_ok=True)
#         path = os.path.join("uploads", file.filename)
#         with open(path, "wb") as f: f.write(await file.read())

#         schema = client.lower().replace(" ", "_")
#         table_map = {
#             "Account Opening": "account_opening_forms",
#             "Loan Application": "loan_applications",
#             "KYC Form": "kyc_forms",
#             "Insurance Claim": "insurance_claims"
#         }
#         table = table_map.get(formType)
#         if not table:
#             return JSONResponse(content={"success": False, "error": "Invalid form type"}, status_code=400)

#         cur_client.execute(f"INSERT INTO {schema}.files (filename, uploader, form_type) VALUES (%s, %s, %s) RETURNING file_id", (file.filename, "test_user", formType))
#         file_id = cur_client.fetchone()[0]
#         conn_client.commit()

#         file_type = detect_file_type(path)
#         if file_type == 'pdf': text = extract_text_from_pdf(path)
#         elif file_type == 'image': text = extract_text_from_image(path)
#         elif file_type == 'excel': text = extract_text_from_excel(path)
#         elif file_type == 'csv': text = extract_text_from_csv(path)
#         elif file_type == 'json': text = extract_text_from_json(path)
#         else: raise ValueError("Unsupported file format")

#         fields = extract_fields_with_phi(text, get_target_fields(formType))
#         return {"success": True, "file_id": str(file_id), "client": client, "formType": formType, "fields": fields}
#     except Exception as e:
#         return JSONResponse(content={"success": False, "error": str(e)}, status_code=500)

# # ------------------- Bank Validation -------------------
# def extract_text_from_image(img):
#     config = "--psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
#     return pytesseract.image_to_string(img, config=config).lower()

# def extract_text_from_pdf_lower(path):
#     return "\n".join([p.get_text().lower() for p in fitz.open(path)])

# def extract_images_from_pdf(path):
#     images = []
#     for page in fitz.open(path):
#         for img in page.get_images(full=True):
#             base = page.parent.extract_image(img[0])
#             images.append(Image.open(io.BytesIO(base["image"])))
#     return images

# MODEL_PATH = "keras_model.h5"
# LABELS_PATH = "labels.txt"
# nlp = spacy.load("en_core_web_sm")

# def load_teachable_model(model_path=MODEL_PATH, labels_path=LABELS_PATH):
#     model = tf.keras.models.load_model(model_path)
#     with open(labels_path) as f: labels = [line.strip() for line in f]
#     return model, labels

# def classify_bank_logo(img, model, labels, threshold=0.80):
#     img = img.resize((224, 224)).convert("RGB")
#     pred = model.predict(np.expand_dims(np.array(img)/255.0, axis=0))[0]
#     idx = np.argmax(pred)
#     return (labels[idx], pred[idx]) if pred[idx] >= threshold else (None, None)

# def extract_bank_names(text):
#     doc = nlp(text)
#     return list({ent.text.title() for ent in doc.ents if ent.label_ == "ORG" and any(w in ent.text.lower() for w in ["bank", "credit union", "association", "trust"])})

# @app.post("/validate_bank")
# async def validate_bank(file: UploadFile = File(...)):
#     try:
#         ext = os.path.splitext(file.filename)[-1].lower()
#         path = os.path.join("uploads", file.filename)
#         with open(path, "wb") as f: f.write(await file.read())

#         text, images = "", []
#         if ext == ".pdf":
#             text = extract_text_from_pdf_lower(path)
#             images = extract_images_from_pdf(path)
#         elif ext in [".png", ".jpg", ".jpeg"]:
#             images = [Image.open(path)]
#         else:
#             return {"success": False, "error": "Unsupported file type for validation."}

#         for img in images: text += "\n" + extract_text_from_image(img)
#         bank_names = extract_bank_names(text)

#         try:
#             model, labels = load_teachable_model()
#             for img in images:
#                 name, conf = classify_bank_logo(img, model, labels)
#                 if name and name not in bank_names: bank_names.append(name)
#         except Exception as e:
#             print("⚠️ Logo classification failed:", e)

#         unique = []
#         for name in bank_names:
#             if not any(fuzz.ratio(name, exist) > 90 for exist in unique):
#                 unique.append(name)

#         return {"success": True, "bank_names": unique}
#     except Exception as e:
#         return JSONResponse(status_code=500, content={"success": False, "error": str(e)})



# ----------------------------------------------------------
# ----------------------------------------------------------
# ----------------------------------------------------------
# ----------------------TEST 3------------------------------

from fastapi import FastAPI, Form, UploadFile, File, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr
import pandas as pd
import psycopg2
import os
import bcrypt
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
import json
import magic
from llama_cpp import Llama

from fuzzywuzzy import fuzz
import traceback
import re
from bank_logo_validator import(
    load_teachable_model,
    classify_bank_logo,
    preprocess_image,
    extract_text_from_image,
    extract_text_from_pdf,
    extract_images_from_pdf,
    extract_potential_acronyms,
    extract_bank_names,
    validate_bank_logo

)

# ------------------- INIT -------------------
app = FastAPI()

FORM_TYPE_KEYWORDS = {
    "account_opening": ["account", "opening", "account opening", "account_opening", "Account Opening", "AO"],
    "kyc": ["kyc", "know your customer", "know_your_customer"],
    "loan_application": ["loan", "application", "loan application", "loan_application", "Loan Application"],
    "insurance_claim": ["insurance", "claim", "insurance_claim","insurance claim"]
}
def detect_form_type_from_filename(filename: str) -> str | None:
    name = os.path.splitext(filename.lower())[0]  # Remove .pdf/.xlsx/.jpg, etc.
    for form_type, keywords in FORM_TYPE_KEYWORDS.items():
        for keyword in keywords:
            if keyword in name:
                return form_type



app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["http://localhost:3000"],  # Update as per your frontend host
    allow_methods=["*"],
    allow_headers=["*"]
)

app.mount("/static", StaticFiles(directory="."), name="static")

# ------------------- DB -------------------
conn_user = psycopg2.connect(dbname="userdb", user="tanushzutshi", password="tan2701", host="localhost", port="5432")
conn_client = psycopg2.connect(dbname="clientdb", user="tanushzutshi", password="tan2701", host="localhost", port="5432")
cur_user = conn_user.cursor()
cur_client = conn_client.cursor()
cur_client.execute("SET search_path TO public, wells_fargo, bank_of_america, chase, msu_fcu, goldman_sachs")

@app.get("/", response_class=HTMLResponse)
def home():
    with open("login_page.html") as f:
        return HTMLResponse(content=f.read())

@app.get("/login_page.html", response_class=HTMLResponse)
def login_page():
    with open("login_page.html") as f:
        return HTMLResponse(content=f.read())

@app.get("/register_page.html", response_class=HTMLResponse)
def register_page():
    with open("register_page.html") as f:
        return HTMLResponse(content=f.read())

@app.get("/upload.html", response_class=HTMLResponse)
def upload_page():
    with open("upload.html") as f:
        return HTMLResponse(content=f.read())

class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    confirmPassword: str
    company: str = None


@app.post("/register")
def register(data: RegisterRequest):
    if data.password != data.confirmPassword:
        return JSONResponse(content={"success": False, "message": "Passwords do not match"}, status_code=400)
    hashed_pw = bcrypt.hashpw(data.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    try:
        cur_user.execute(
            "INSERT INTO users (username, password, email, company) VALUES (%s, %s, %s, %s)",
            (data.username, hashed_pw, data.email, data.company)
        )
        conn_user.commit()
        return {"success": True}
    except psycopg2.Error as e:
        conn_user.rollback()
        return JSONResponse(content={"success": False, "message": str(e)}, status_code=500)

class LoginRequest(BaseModel):
    username: str
    password: str

@app.post("/login")
def login(data: LoginRequest):
    cur_user.execute("SELECT password FROM users WHERE username = %s", (data.username,))
    row = cur_user.fetchone()
    if row and bcrypt.checkpw(data.password.encode('utf-8'), row[0].encode('utf-8')):
        return {"success": True}
    return JSONResponse(content={"success": False}, status_code=401)

# ------------------- PHI-2 MODEL -------------------
MODEL_PATH = "/Users/tanushzutshi/Downloads/phi-2.Q3_K_M.gguf"
llm = Llama(model_path=MODEL_PATH, n_ctx=2048, n_threads=6)

# ------------------- EXTRACT TEXT -------------------
def detect_file_type(file_path):
    mime = magic.from_file(file_path, mime=True)
    if file_path.endswith('.json'):
        return 'json'
    elif 'pdf' in mime:
        return 'pdf'
    elif 'spreadsheet' in mime or file_path.endswith(('.xls', '.xlsx')):
        return 'excel'
    elif 'csv' in mime:
        return 'csv'
    elif 'image' in mime or file_path.endswith(('.png', '.jpg', '.jpeg')):
        return 'image'
    else:
        return 'unknown'

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        if page.get_text().strip():
            text += page.get_text()
        else:
            pix = page.get_pixmap(dpi=300)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            text += pytesseract.image_to_string(img)
    return text

# def extract_text_from_excel(path): return pd.read_excel(path).astype(str).to_string(index=False)
def extract_text_from_excel(path):
    try:
        # Load the Excel file into a DataFrame
        df = pd.read_excel(path)
        # Join all the columns and rows into a single string
        text = " ".join(df.astype(str).apply(lambda x: ' '.join(x), axis=1))
        print(text)  # Print out the text for debugging
        return text
    except Exception as e:
        print(f"Error extracting text from Excel: {e}")
        return ""
def extract_text_from_csv(path): return pd.read_csv(path).astype(str).to_string(index=False)
# def extract_text_from_image(path): return pytesseract.image_to_string(Image.open(path))
# def extract_text_from_json(path): return json.dumps(json.load(open(path)), indent=2)
# def extract_text_from_json(path):
#     data = json.load(open(path))
#     # Flatten JSON to extract all strings
#     def flatten(obj):
#         if isinstance(obj, dict):
#             return ' '.join(flatten(v) for v in obj.values())
#         elif isinstance(obj, list):
#             return ' '.join(flatten(v) for v in obj)
#         else:
#             return str(obj)
#     return flatten(data).lower()

def extract_text_from_json(path):
    def flatten_json(obj, parent_key=''):
        lines = []
        if isinstance(obj, dict):
            for k, v in obj.items():
                new_key = f"{parent_key} {k}".strip()
                lines.extend(flatten_json(v, new_key))
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                lines.extend(flatten_json(item, f"{parent_key} [{i}]"))
        else:
            lines.append(f"{parent_key}: {obj}")
        return lines

    with open(path, "r") as f:
        data = json.load(f)

    return "\n".join(flatten_json(data))

# ------------------- FIELD MAPPING -------------------
def get_target_fields(form_type: str):
    common = ["First Name", "Last Name", "Email", "Phone Number"]
    specifics = {
        "Account Opening": ["Account Type"],
        "Loan Application": ["Loan Amount", "Term"],
        "KYC Form": ["ID Type", "ID Number"],
        "Insurance Claim": ["Claim Number", "Incident Date"]
    }
    return common + specifics.get(form_type, [])

# ------------------- PHI-2 FIELD EXTRACTION -------------------
def extract_fields_with_phi(text, fields):
    prompt = (
        f"Extract the following fields ONLY from the text below. Output JSON ONLY with these exact keys. No explanations, no extra text.\n\n"
        f"Fields: {', '.join(fields)}\n\n"
        f"Text:\n{text.strip()[:1500]}\n\nJSON:"
    )
    try:
        output = llm(prompt, max_tokens=512)["choices"][0]["text"]
        json_start = output.find("{")
        json_end = output.rfind("}") + 1
        return json.loads(output[json_start:json_end])
    except Exception as e:
        print("⚠️ Parsing error:", e)
        return {}

def detect_form_type_from_filename(filename: str):
    filename = filename.lower()
    if "account" in filename and "open" in filename:
        return "Account Opening"
    elif "loan" in filename:
        return "Loan Application"
    elif "kyc" in filename:
        return "KYC Form"
    elif "claim" in filename or "insurance" in filename:
        return "Insurance Claim"
    return None


# ------------------- MAIN UPLOAD ENDPOINT -------------------
# @app.post("/upload")
# async def upload_file(client: str = Form(...), formType: str = Form(...), file: UploadFile = File(...)):
#     try:
#         os.makedirs("uploads", exist_ok=True)
#         save_path = os.path.join("uploads", file.filename)
#         with open(save_path, "wb") as f:
#             f.write(await file.read())

#         schema = client.lower().replace(" ", "_")
#         table_map = {
#             "Account Opening": "account_opening_forms",
#             "Loan Application": "loan_applications",
#             "KYC Form": "kyc_forms",
#             "Insurance Claim": "insurance_claims"
#         }
#         table_name = table_map.get(formType)
#         if not table_name:
#             return JSONResponse(content={"success": False, "error": "Invalid form type"}, status_code=400)

#         cur_client.execute(
#             f"INSERT INTO {schema}.files (filename, uploader, form_type) VALUES (%s, %s, %s) RETURNING file_id",
#             (file.filename, "test_user", formType)
#         )
#         file_id = cur_client.fetchone()[0]
#         conn_client.commit()
#         print(f"✅ File uploaded and inserted into {schema}.files table successfully. File ID: {file_id}")

#         file_type = detect_file_type(save_path)
#         if file_type == 'pdf':
#             text = extract_text_from_pdf(save_path)
#         elif file_type == 'image':
#             text = extract_text_from_image(save_path)
#         elif file_type == 'excel':
#             text = extract_text_from_excel(save_path)
#         elif file_type == 'csv':
#             text = extract_text_from_csv(save_path)
#         elif file_type == 'json':
#             text = extract_text_from_json(save_path)
#         else:
#             return JSONResponse(content={"success": False, "error": "Unsupported file format"}, status_code=400)
#         print(f"File selected is of type: {file_type}")
#         target_fields = get_target_fields(formType)
#         extracted_fields = extract_fields_with_phi(text, target_fields)
#         print(extracted_fields)
#         print("📎 Extracted Text (first 500 chars):", text[:500])
#         print("🧾 Target Fields:", target_fields)
#         print("🧠 Extracted Fields:", extracted_fields)
        
#         return {
#             "success": True,
#             "file_id": str(file_id),
#             "client": client,
#             "formType": formType,
#             "fields": extracted_fields
#         }

#     except Exception as e:
#         return JSONResponse(content={"success": False, "error": str(e)}, status_code=500)

@app.post("/upload")
async def upload_file(
    client: str = Form(...),
    formType: str = Form(...),
    file: UploadFile = File(...)
):
    try:
        os.makedirs("uploads", exist_ok=True)
        save_path = os.path.join("uploads", file.filename)
        with open(save_path, "wb") as f:
            f.write(await file.read())

        detected_form_type = detect_form_type_from_filename(file.filename)
        print(f"📁 Filename: {file.filename}")
        print(f"🔍 Detected form type: {detected_form_type}")
        print(f"✅ Selected form type: {formType}")

        if not detected_form_type:
            raise HTTPException(status_code=400, detail="❌ Could not detect form type from filename. Upload rejected.")

        if detected_form_type.strip().lower() != formType.strip().lower():
            raise HTTPException(status_code=400, detail=f"❌ Mismatched form type: expected '{formType}', detected '{detected_form_type}'.")

        schema = client.lower().replace(" ", "_")



        # --- Bank validation logic ---
        file_ext = os.path.splitext(file.filename)[-1].lower()
        full_text = ""
        images = []

        # if file_ext == ".pdf":
        #     full_text = extract_text_from_pdf(save_path)
        #     images = extract_images_from_pdf(save_path)
        # elif file_ext in [".png", ".jpg", ".jpeg"]:
        #     images = [Image.open(save_path)]
        # else:
        #     return JSONResponse(content={"success": False, "error": "Unsupported file format for bank validation."}, status_code=400)

        if file_ext == ".pdf":
            doc = fitz.open(save_path)

            for page in doc:
                text = page.get_text()
                if text.strip():
                    full_text += text.lower()
                else:
                    pix = page.get_pixmap(dpi=300)
                    img = Image.open(io.BytesIO(pix.tobytes("png")))
                    full_text += "\n" + extract_text_from_image(img)
                    images.append(img)

            # Add embedded images (like logos) explicitly
            images += extract_images_from_pdf(save_path)
 
        elif file_ext in [".png", ".jpg", ".jpeg"]:
            img = Image.open(save_path)
            images = [img]
            full_text += extract_text_from_image(img)

        # else:
        #     return JSONResponse(content={"success": False, "error": "Unsupported file format for bank validation."}, status_code=400)

        else:
            print("📄 Detected non-image file. Proceeding with text-only bank name extraction.")
            text = ""
            if file_ext in [".xlsx", ".xls"]:
                text = extract_text_from_excel(save_path)
            elif file_ext == ".csv":
                text = extract_text_from_csv(save_path)
            elif file_ext == ".json":
                text = extract_text_from_json(save_path)
            else:
                return JSONResponse(content={"success": False, "error": "Unsupported file format"}, status_code=400)

            full_text += text.lower()

        # OCR text from images
        for img in images:
            full_text += "\n" + extract_text_from_image(img)
        
        # validation_result = validate_form_fields(text, formType)
        # if not validation_result["is_valid"]:
        #     return JSONResponse(
        #         status_code=400,
        #         content={
        #             "success": False,
        #             "error": f"Uploaded file does not match expected fields for '{formType}'.",
        #             "missing_fields": validation_result["missing_fields"],
        #             "match_ratio": validation_result["match_ratio"]
        #         }
        #     )

        detected_names = extract_bank_names(full_text)
        # additional
        if not detected_names:
            fallback_candidates = ["wells fargo","Wells Fargo" ,"Bank of America", "Goldman Sachs", "Chase", "American bank", "msu fcu", "MSU FCU", "Michigan State University Federal Credit Union","Laurentian Bank", "laurentian Bank Securities"]
            for candidate in fallback_candidates:
                if candidate in full_text.lower():
                    detected_names.append(candidate.title())
            if detected_names:
                print("🛟 Fallback matched bank name(s):", detected_names)

        try:
            # model, labels = load_teachable_model()
            # for img in images:
            #     name, conf = classify_bank_logo(img, model, labels)
            #     if name and name not in detected_names:
            #         detected_names.append(name)
            #         break
            model, labels = load_teachable_model()
            for img in images:
                name, conf = classify_bank_logo(img, model, labels)
                if name:
                    # ✂️ Clean the name: strip leading digits/spaces like "4 Goldman Sachs"
                    cleaned_name = re.sub(r"^\d+\s*", "", name).strip()
                    if cleaned_name and cleaned_name.lower() not in [n.lower() for n in detected_names]:
                        detected_names.append(cleaned_name)
                        break
        except Exception as e:
            print(f"⚠️ Logo classification failed: {e}")

        # Deduplicate names
        clean_names = []
        for name in detected_names:
            if not any(fuzz.ratio(name, existing) >= 50 for existing in clean_names):
                clean_names.append(name)

        print("Detected bank names:", clean_names)

        # Compare with selected bank from dropdown
        # client_clean = client.lower().replace("_", " ").replace("-", " ")
        # match_found = any(fuzz.ratio(client_clean, name.lower()) > 70 for name in clean_names)
        # print(f"Client selected: '{client_clean}'")
        # for name in clean_names:
        #     print(f"Comparing with: '{name.lower()}' => Fuzz ratio: {fuzz.ratio(client_clean, name.lower())}")        
        # if not match_found:
        #     return JSONResponse(
        #         content={
        #             "success": False,
        #             "error": f"Uploaded file does not match the selected bank '{client}'. Detected: {clean_names}"
        #         },
        #         status_code=400
        #     )
        client_clean = client.lower().replace("_", " ").replace("-", " ").strip()
        print(f"🔍 Client selected: '{client_clean}'")
        print(f"🧠 Cleaned detected bank names: {clean_names}")

        # match_found = False
        # for name in clean_names:
        #     name_clean = name.lower().strip()
        #     score = fuzz.ratio(client_clean, name_clean)
        #     print(f"⚖️ Comparing with '{name_clean}' → Fuzz ratio: {score}")
        #     if score >= 50:
        #         match_found = True
        #         break
        
        match_found = False
        client_words = set(client_clean.split())

        for name in clean_names:
            name_words = set(name.lower().strip().split())
            overlap = client_words & name_words
            print(f"🔍 Comparing '{client_clean}' with '{name.lower().strip()}': Overlap → {overlap}")
            if overlap:
                match_found = True
                break

        if not match_found:
            return JSONResponse(
                content={
                    "success": False,
                    "error": f"Uploaded file does not match the selected bank '{client}'. Detected: {clean_names}"
                },
                status_code=400
            )

        filename_form_type = detect_form_type_from_filename(file.filename)
        # content_form_type = detect_form_type_from_text(full_text)
        detected_form_type = filename_form_type 

        if detected_form_type and detected_form_type != formType:
            return JSONResponse(
                content={
                    "success": False,
                    "error": f"Form type mismatch. You selected '{formType}', but the uploaded document seems to be a '{detected_form_type}'."
                },
                status_code=400
        )
        # Proceed with normal processing
        table_map = {
            "Account Opening": "account_opening_forms",
            "Loan Application": "loan_applications",
            "KYC Form": "kyc_forms",
            "Insurance Claim": "insurance_claims"
        }
        table_name = table_map.get(formType)
        if not table_name:
            return JSONResponse(content={"success": False, "error": "Invalid form type"}, status_code=400)

        cur_client.execute(
            f"INSERT INTO {schema}.files (filename, uploader, form_type) VALUES (%s, %s, %s) RETURNING file_id",
            (file.filename, "test_user", formType)
        )
        file_id = cur_client.fetchone()[0]
        conn_client.commit()

        file_type = detect_file_type(save_path)

        if file_type == 'pdf':
            text = extract_text_from_pdf(save_path)
        elif file_type == 'image':
            text = extract_text_from_image(Image.open(save_path))
        elif file_type == 'excel':
            text = extract_text_from_excel(save_path)
        elif file_type == 'csv':
            text = extract_text_from_csv(save_path)
        elif file_type == 'json':
            text = extract_text_from_json(save_path)
            print("📝 Extracted text from JSON:", text) 
        else:
            return JSONResponse(content={"success": False, "error": "Unsupported file format"}, status_code=400)

        target_fields = get_target_fields(formType)
        extracted_fields = extract_fields_with_phi(text, target_fields)

        return {
            "success": True,
            "file_id": str(file_id),
            "client": client,
            "formType": formType,
            "fields": extracted_fields
        }

    except Exception as e:
        traceback.print_exc()
        return JSONResponse(content={"success": False, "error": str(e)}, status_code=500)

@app.get("/extraction.html", response_class=HTMLResponse)
def extraction_page():
    with open("extraction.html") as f:
        return HTMLResponse(content=f.read())
