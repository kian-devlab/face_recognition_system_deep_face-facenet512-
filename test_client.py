# import cv2
# import requests
#
# REGISTER_URL = "http://127.0.0.1:8000/register"
# VERIFY_URL = "http://127.0.0.1:8000/verify"
#
# cap = cv2.VideoCapture(0)
#
# print("--- Face Auth Test Client ---")
# print("Press 'r' to register a face.")
# print("Press 'v' to verify a face (login).")
# print("Press 'q' to quit.\n")
#
# while True:
#     ret, frame = cap.read()
#     if not ret:
#         print("Failed to grab frame from webcam.")
#         break
#
#     cv2.imshow("Webcam Client", frame)
#     key = cv2.waitKey(1) & 0xFF
#
#     if key == ord('r'):
#         name = input("\nEnter name for registration: ")
#         cv2.imwrite("temp.jpg", frame)
#         print("Sending to server for registration...")
#
#         with open("temp.jpg", "rb") as f:
#             response = requests.post(REGISTER_URL, data={"name": name}, files={"file": f})
#         print("Server Response:", response.json())
#
#     elif key == ord('v'):
#         cv2.imwrite("temp.jpg", frame)
#         print("\nSending to server for verification...")
#
#         with open("temp.jpg", "rb") as f:
#             response = requests.post(VERIFY_URL, files={"file": f})
#         print("Server Response:", response.json())
#
#     elif key == ord('q'):
#         break
#
# cap.release()
# cv2.destroyAllWindows()

# import cv2
# import requests
# import time
#
# REGISTER_URL = "http://127.0.0.1:8000/register"
# VERIFY_URL = "http://127.0.0.1:8000/verify"
#
# cap = cv2.VideoCapture(0)
#
# print("--- Face Auth Test Client ---")
# print("Press 'r' to register (Guided 5-Step Capture).")
# print("Press 'a' to toggle AUTO-VERIFY mode.")
# print("Press 'q' to quit.\n")
#
# auto_verify = False
# last_verify_time = 0
# verify_interval = 1.5
#
# # The 5 angles we want to capture
# capture_steps = [
#     "1/5: Look straight at the camera",
#     "2/5: Turn your head slightly LEFT",
#     "3/5: Turn your head slightly RIGHT",
#     "4/5: Tilt your head slightly UP",
#     "5/5: Tilt your head slightly DOWN"
# ]
#
# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break
#
#     if auto_verify:
#         cv2.putText(frame, "AUTO-VERIFY: ON", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#     else:
#         cv2.putText(frame, "Press 'R' to Register | 'A' for Auto-Login", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
#                     (200, 200, 200), 1)
#
#     cv2.imshow("Webcam Client", frame)
#     key = cv2.waitKey(1) & 0xFF
#
#     # 1. THE GUIDED 5-STEP REGISTRATION
#     if key == ord('r'):
#         name = input("\nEnter name for registration: ")
#         success_count = 0
#
#         for step_instruction in capture_steps:
#             start_time = time.time()
#             capture_duration = 3.0  # 3 seconds per step
#
#             # Inner loop: Keep the camera live while counting down
#             while True:
#                 ret, live_frame = cap.read()
#                 elapsed = time.time() - start_time
#                 time_left = max(0, int(capture_duration - elapsed) + 1)
#
#                 # Draw the instructions on the screen
#                 cv2.putText(live_frame, step_instruction, (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
#
#                 # Draw the countdown timer (Large red number)
#                 if time_left > 0:
#                     cv2.putText(live_frame, str(time_left), (280, 250), cv2.FONT_HERSHEY_SIMPLEX, 4, (0, 0, 255), 5)
#
#                 cv2.imshow("Webcam Client", live_frame)
#                 cv2.waitKey(1)
#
#                 # When 3 seconds are up, break the loop and snap the picture!
#                 if elapsed >= capture_duration:
#                     # Flash the screen green to show it captured
#                     live_frame[:] = (0, 255, 0)
#                     cv2.imshow("Webcam Client", live_frame)
#                     cv2.waitKey(100)  # Show green flash for a split second
#
#                     # Save the last actual camera frame
#                     cv2.imwrite("temp.jpg", live_frame)
#                     print(f"Captured: {step_instruction.split(':')[1]}")
#                     break
#
#             # Send the captured frame to the server
#             try:
#                 with open("temp.jpg", "rb") as f:
#                     response = requests.post(REGISTER_URL, data={"name": name}, files={"file": f})
#
#                 if response.json().get('status') == 'success':
#                     success_count += 1
#             except Exception as e:
#                 print(f"Error sending image: {e}")
#
#         print(f"\n[DONE] Successfully registered {success_count} out of 5 angles for {name}!\n")
#
#     # 2. TOGGLE AUTO-VERIFY
#     elif key == ord('a'):
#         auto_verify = not auto_verify
#         if auto_verify:
#             print("\n[AUTO-VERIFY ON] Scanning every 1.5 seconds...")
#         else:
#             print("\n[AUTO-VERIFY OFF]")
#
#     # 3. AUTOMATED VERIFICATION LOGIC
#     current_time = time.time()
#     if auto_verify and (current_time - last_verify_time > verify_interval):
#         cv2.imwrite("temp.jpg", frame)
#
#         try:
#             with open("temp.jpg", "rb") as f:
#                 response = requests.post(VERIFY_URL, files={"file": f})
#
#             data = response.json()
#             if data.get('status') == 'success':
#                 print(f"[ACCESS GRANTED] Hello, {data.get('name')}! (Confidence: {data.get('confidence')})")
#             else:
#                 print(f"[DENIED] {data.get('message')}")
#
#         except Exception as e:
#             pass  # Suppress network errors during auto-loop
#
#         last_verify_time = current_time
#
#     # 4. QUIT
#     elif key == ord('q'):
#         break
#
# cap.release()
# cv2.destroyAllWindows()

import cv2
import requests
import time

REGISTER_URL = "http://127.0.0.1:8000/register"
VERIFY_URL = "http://127.0.0.1:8000/verify"

# 1. Load the ultra-fast local face detector (Runs on client)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

cap = cv2.VideoCapture(0)

print("--- Face Auth Test Client ---")
print("Press 'r' to register (Guided 5-Step Capture).")
print("Press 'a' to toggle AUTO-VERIFY mode.")
print("Press 'q' to quit.\n")

auto_verify = False
last_verify_time = 0
cooldown_seconds = 3.0  # Wait 3 seconds after an attempt

capture_steps = [
    "1/5: Look straight at the camera",
    "2/5: Turn your head slightly LEFT",
    "3/5: Turn your head slightly RIGHT",
    "4/5: Tilt your head slightly UP",
    "5/5: Tilt your head slightly DOWN"
]

while True:
    ret, frame = cap.read()
    if not ret:
        break

    if auto_verify:
        cv2.putText(frame, "AUTO-VERIFY: ON (Looking for faces...)", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                    (0, 255, 0), 2)
    else:
        cv2.putText(frame, "Press 'R' to Register | 'A' for Auto-Login", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                    (200, 200, 200), 1)

    cv2.imshow("Webcam Client", frame)
    key = cv2.waitKey(1) & 0xFF

    # --- 1. REGISTRATION LOGIC ---
    # --- 1. REGISTRATION LOGIC ---
    if key == ord('r'):
        name = input("\nEnter name for registration: ")
        success_count = 0

        for step_instruction in capture_steps:
            start_time = time.time()
            capture_duration = 3.0

            while True:
                ret, live_frame = cap.read()
                elapsed = time.time() - start_time
                time_left = max(0, int(capture_duration - elapsed) + 1)

                cv2.putText(live_frame, step_instruction, (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                if time_left > 0:
                    cv2.putText(live_frame, str(time_left), (280, 250), cv2.FONT_HERSHEY_SIMPLEX, 4, (0, 0, 255), 5)

                cv2.imshow("Webcam Client", live_frame)
                cv2.waitKey(1)

                if elapsed >= capture_duration:
                    # FIX 1: Save the REAL image FIRST!
                    cv2.imwrite("temp.jpg", live_frame)

                    # THEN flash the screen green
                    flash_frame = live_frame.copy()
                    flash_frame[:] = (0, 255, 0)
                    cv2.imshow("Webcam Client", flash_frame)
                    cv2.waitKey(100)
                    break

            # FIX 2: This block is now indented to be INSIDE the for loop,
            # so it sends all 5 images to the server!
            try:
                with open("temp.jpg", "rb") as f:
                    response = requests.post(REGISTER_URL, data={"name": name}, files={"file": f})

                server_response = response.json()
                if server_response.get('status') == 'success':
                    success_count += 1
                else:
                    print(f"Server rejected photo: {server_response.get('message')}")

            except Exception as e:
                print(f"Critical API Error: {e}")

        # This prints when the loop finishes all 5 attempts
        print(f"\n[DONE] Successfully registered {success_count} out of 5 angles for {name}!\n")

    # --- 2. TOGGLE AUTO-VERIFY ---
    elif key == ord('a'):
        auto_verify = not auto_verify
        if auto_verify:
            print("\n[AUTO-VERIFY ON] Waiting for a human face to appear...")
        else:
            print("\n[AUTO-VERIFY OFF]")

    # --- 3. SMART AUTOMATED VERIFICATION ---
    current_time = time.time()

    # Only run if Auto is ON AND the 3-second cooldown has passed
    if auto_verify and (current_time - last_verify_time > cooldown_seconds):

        # Fast local check: Convert frame to grayscale and look for a face
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100))

        # If a face is detected locally, THEN send to backend
        if len(faces) > 0:
            print("Face detected! Sending to backend for verification...")
            cv2.imwrite("temp.jpg", frame)

            try:
                with open("temp.jpg", "rb") as f:
                    response = requests.post(VERIFY_URL, files={"file": f})

                data = response.json()
                if data.get('status') == 'success':
                    print(f"[ACCESS GRANTED] Hello, {data.get('name')}! (Confidence: {data.get('confidence')})")
                else:
                    print(f"[DENIED] {data.get('message')}")

            except Exception as e:
                pass

                # Reset the cooldown timer ONLY after we actually attempted a login
            last_verify_time = current_time

    # --- 4. QUIT ---
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
