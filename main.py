# from fastapi import FastAPI, UploadFile, File, Form
# import psycopg2
# import numpy as np
# from deepface import DeepFace
# import cv2
#
# app = FastAPI(title="Facial Recognition API")
#
# # 1. Database Connection
# try:
#     conn = psycopg2.connect(
#         dbname="facedb", user="myuser", password="mypassword", host="localhost", port="5433"
#     )
#     cursor = conn.cursor()
#
#     # 2. Initialize Database Table for 512 Dimensions (Facenet512)
#     cursor.execute("CREATE EXTENSION IF NOT EXISTS vector;")
#     cursor.execute("""
#                    CREATE TABLE IF NOT EXISTS users
#                    (
#                        id
#                        SERIAL
#                        PRIMARY
#                        KEY,
#                        name
#                        VARCHAR
#                    (
#                        100
#                    ),
#                        embedding vector
#                    (
#                        512
#                    )
#                        );
#                    """)
#     conn.commit()
#     print("Database connected and table ready.")
# except Exception as e:
#     print(f"Database connection failed: {e}")
#
#
# # Helper to convert uploaded image to OpenCV format
# # async def read_image(file: UploadFile):
# #     contents = await file.read()
# #     nparr = np.fromstring(contents, np.uint8)
# #     return cv2.imdecode(nparr, cv2.IMREAD_COLOR)
# # Helper to convert uploaded image to OpenCV format
# async def read_image(file: UploadFile):
#     contents = await file.read()
#     nparr = np.frombuffer(contents, np.uint8) # <-- Changed fromstring to frombuffer
#     return cv2.imdecode(nparr, cv2.IMREAD_COLOR)
#
# @app.post("/register")
# async def register_face(name: str = Form(...), file: UploadFile = File(...)):
#     img = await read_image(file)
#
#     try:
#         # Extract the embedding using the high-accuracy models
#         result = DeepFace.represent(
#             img_path=img,
#             model_name="Facenet512",
#             detector_backend="retinaface",
#             enforce_detection=True
#         )
#         embedding = result[0]["embedding"]
#
#         # Save to PostgreSQL
#         cursor.execute(
#             "INSERT INTO users (name, embedding) VALUES (%s, %s)",
#             (name, embedding)
#         )
#         conn.commit()
#         return {"status": "success", "message": f"User {name} registered successfully."}
#
#     except ValueError:
#         return {"status": "error", "message": "No face detected. Please try again."}
#     except Exception as e:
#         return {"status": "error", "message": str(e)}
#
#
# @app.post("/verify")
# async def verify_face(file: UploadFile = File(...)):
#     img = await read_image(file)
#
#     try:
#         # Extract embedding from the login attempt
#         result = DeepFace.represent(
#             img_path=img,
#             model_name="Facenet512",
#             detector_backend="retinaface",
#             enforce_detection=True
#         )
#         login_embedding = result[0]["embedding"]
#
#         # Search for closest match using Cosine Distance
#         cursor.execute("""
#                        SELECT name, embedding <=> %s::vector AS distance
#                        FROM users
#                        ORDER BY distance ASC
#                            LIMIT 1;
#                        """, (login_embedding,))
#
#         match = cursor.fetchone()
#
#         # Threshold check: Lower distance means a closer match
#         if match and match[1] < 0.35:
#             return {"status": "success", "name": match[0], "confidence": round(1 - match[1], 4)}
#         else:
#             return {"status": "failed", "message": "Face not recognized or confidence too low."}
#
#     except ValueError:
#         return {"status": "error", "message": "No face detected."}

from fastapi import FastAPI, UploadFile, File, Form
import psycopg2
import numpy as np
from deepface import DeepFace
import cv2
from contextlib import asynccontextmanager


# 1. Initialize Database on Startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        conn = psycopg2.connect(dbname="facedb", user="myuser", password="mypassword", host="localhost", port="5433")
        cursor = conn.cursor()
        cursor.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS users
                       (
                           id
                           SERIAL
                           PRIMARY
                           KEY,
                           name
                           VARCHAR
                       (
                           100
                       ),
                           embedding vector
                       (
                           512
                       )
                           );
                       """)
        conn.commit()
        cursor.close()
        conn.close()
        print("Database connected and table initialized.")
    except Exception as e:
        print(f"Startup DB Error (Is Docker running?): {e}")
    yield


app = FastAPI(title="Facial Recognition API", lifespan=lifespan)


# Helper function to get a fresh DB cursor per request
def get_db():
    conn = psycopg2.connect(dbname="facedb", user="myuser", password="mypassword", host="localhost", port="5433")
    return conn, conn.cursor()


async def read_image(file: UploadFile):
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    return cv2.imdecode(nparr, cv2.IMREAD_COLOR)


@app.post("/register")
async def register_face(name: str = Form(...), file: UploadFile = File(...)):
    img = await read_image(file)
    try:
        result = DeepFace.represent(img_path=img, model_name="Facenet512", detector_backend="retinaface",
                                    enforce_detection=True)
        embedding = result[0]["embedding"]

        # Grab a fresh connection, execute, and close
        conn, cursor = get_db()
        cursor.execute("INSERT INTO users (name, embedding) VALUES (%s, %s)", (name, embedding))
        conn.commit()
        cursor.close()
        conn.close()

        return {"status": "success", "message": f"User {name} registered successfully."}

    except ValueError:
        return {"status": "error", "message": "No face detected in the image."}
    except Exception as e:
        # Returns a clean JSON error instead of crashing the client
        return {"status": "error", "message": str(e)}


@app.post("/verify")
async def verify_face(file: UploadFile = File(...)):
    img = await read_image(file)
    try:
        result = DeepFace.represent(img_path=img, model_name="Facenet512", detector_backend="retinaface",
                                    enforce_detection=True)
        login_embedding = result[0]["embedding"]

        # Grab a fresh connection, execute, and close
        conn, cursor = get_db()
        cursor.execute("""
                       SELECT name, embedding <=> %s::vector AS distance
                       FROM users
                       ORDER BY distance ASC
                           LIMIT 1;
                       """, (login_embedding,))
        match = cursor.fetchone()
        cursor.close()
        conn.close()

        # Threshold: Lower distance = better match
        if match and match[1] < 0.35:
            return {"status": "success", "name": match[0], "confidence": round(1 - match[1], 4)}
        else:
            return {"status": "failed", "message": "Face not recognized."}

    except ValueError:
        return {"status": "error", "message": "No face detected in the image."}
    except Exception as e:
        return {"status": "error", "message": str(e)}