import cv2
import numpy as np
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

with open("../../decoded.zip", "wb+") as outf:
    for i in range(num_frames):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        res, frame = cap.read()

        if frame is None:
            continue

        frame_results = []

        if np.allclose(frame, (frame.copy() * 0 + 255), atol=40):
            print("skipping empty frame")
            continue

        for j in range(6):
            raw_sub_frame = frame[:,:,j//2]

            frame_copy = raw_sub_frame.copy()
            frame_copy[:,:] = 1

            if j % 2 == 0:
                sub_frame = (np.isclose(raw_sub_frame, frame_copy * 255, atol=40) + np.isclose(raw_sub_frame, frame_copy * 170, atol=40)) * 255
            else:
                sub_frame = (np.isclose(raw_sub_frame, frame_copy * 255, atol=40) + np.isclose(raw_sub_frame, frame_copy * 85, atol=40)) * 255

            img = Image.fromarray(sub_frame.astype(np.uint8)).tobytes()

            result = qrlyzer.detect_and_decode_from_bytes(img, frame.shape[0], frame.shape[1])

            if result:
                if result[0] in complete_result:
                    continue

                print(result)
                frame_results.append(result[0])

        if frame_results:
            for part in sorted(frame_results):
                # remove the chunk index that was included for sorting order
                print("found part", i)
                complete_result += part[1:]

    print(len(complete_result))

    decodedtext = base45.b45decode(complete_result)

    outf.write(decodedtext)


