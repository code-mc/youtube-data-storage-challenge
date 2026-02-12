import numpy as np
import qrcode
from PIL import Image
from qrcode.main import QRCode
import shutil, os


def chunks(lst, n):
    """Yield successive n-sized chunks from lst."""
    for i in range(0, len(lst), n):
        yield lst[i:i + n]

import base45


def b45encode(data: bytes) -> str:
    encoded_data = base45.b45encode(data).decode('ascii')
    return encoded_data

def b45decode(str_data: str) -> bytes:
    decoded_bytes = base45.b45decode(str_data)
    return decoded_bytes


# max_size_bytes = 2331
# max_size_bytes = 3391
max_size_bytes = 3390

shutil.rmtree("./out_frames", ignore_errors=True)
os.mkdir("out_frames")

images = []

with open("../../data.txt.zip", "rb") as inf:
    all_data = base45.b45encode(inf.read()).decode()
    # all_data = base64.b64encode(inf.read()).decode()

    print("DATA SIZE", len(all_data))

    for i, chunk in enumerate(chunks(all_data, max_size_bytes)):
        qr = QRCode(
            version=40,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            border=5,
        )

        qr.add_data(str(len(images)) + chunk)
        img = qr.make_image()

        images.append(img.get_image())

        if len(images) == 3:
            img_1, img_2, img_3 = images

            img_1 = np.array(img_1.convert("RGB"))
            img_2 = np.array(img_2.convert("RGB"))
            img_3 = np.array(img_3.convert("RGB"))

            img_1[:,:,1] = img_2[:,:,0]
            img_1[:,:,2] = img_3[:,:,0]

            Image.fromarray(img_1).save(f'./out_frames/out_{str(i).rjust(5, "0")}.png')
            images = []

    if images:
        img_1 = images[0]
        img_1 = np.array(img_1.convert("RGB"))

        img_1[:,:,1:] = 1

        for img_idx, img_x in enumerate(images[1:]):
            img_1[:,:,img_idx + 1] = img_x[:,:,0]

        Image.fromarray(img_1).save(f'./out_frames/out_{str(i).rjust(5, "0")}.png')

    # write some white frames at the end to get the minimal video length to upload
    for ii in range(30):
        img_1[:,:,:] = 255
        Image.fromarray(img_1).save(f'./out_frames/out_{str(i+ii+1).rjust(5, "0")}.png')

import ffmpeg

(
    ffmpeg.input('./out_frames/*.png', pattern_type='glob', framerate=30)
    .output('out.mp4', preset="ultrafast", qp="0")
    .run()
)
