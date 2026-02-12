import cv2
import qrlyzer
from PIL import Image

import base45

import sys


def b45encode(data: bytes) -> str:
    encoded_data = base45.b45encode(data).decode('ascii')
    return encoded_data

def b45decode(str_data: str) -> bytes:
    decoded_bytes = base45.b45decode(str_data)
    return decoded_bytes

cap = cv2.VideoCapture(sys.argv[1])
num_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

detector = cv2.QRCodeDetector()

complete_result = ""

past_results = []

with open("../../decoded.zip", "wb+") as outf:
    for i in range(num_frames):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        res, frame = cap.read()

        img = Image.fromarray(frame).convert("L").tobytes()

        result = qrlyzer.detect_and_decode_from_bytes(img, frame.shape[0], frame.shape[1])

        if not result:
            print(i, "no valid qr code found in frame, skipping")
            continue

        if result[0] in past_results:
            print("duplicate frame?")
            continue

        print(result)
        print(i)

        past_results.append(result[0])

        complete_result += result[0]

    # decodedtext = base64.b64decode(complete_result)
    decodedtext = base45.b45decode(complete_result)

    outf.write(decodedtext)


