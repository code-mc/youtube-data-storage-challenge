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

def combine_2_images(out, img_1, img_2, channel):
    mask_11 = np.where(img_1[:, :, 0] & img_2[:, :, 0])
    mask_00 = np.where((~img_1[:, :, 0]) & (~img_2[:, :, 0]))
    mask_01 = np.where((~img_1[:, :, 0]) & img_2[:, :, 0])
    mask_10 = np.where(img_1[:, :, 0] & (~img_2[:, :, 0]))

    out[mask_11[0], mask_11[1], channel] = 255
    out[mask_00[0], mask_00[1], channel] = 0
    out[mask_01[0], mask_01[1], channel] = 85
    out[mask_10[0], mask_10[1], channel] = 170

    return out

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

        if len(images) == 6:
            img_1, img_2, img_3, img_4, img_5, img_6 = images

            out = np.array(img_1.convert("RGB")).copy()

            img_1 = np.array(img_1.convert("RGB"))
            img_2 = np.array(img_2.convert("RGB"))
            img_3 = np.array(img_3.convert("RGB"))
            img_4 = np.array(img_4.convert("RGB"))
            img_5 = np.array(img_5.convert("RGB"))
            img_6 = np.array(img_6.convert("RGB"))

            combine_2_images(out, img_1, img_2, channel=0)
            combine_2_images(out, img_3, img_4, channel=1)
            combine_2_images(out, img_5, img_6, channel=2)

            Image.fromarray(out).save(f'./out_frames/out_{str(i).rjust(5, "0")}.png')
            images = []

    if images:
        blank_image = np.array(img.get_image().convert("RGB"))
        blank_image[:,:,:] = 255
        blank_image = Image.fromarray(blank_image)

        while len(images) < 6:
            images.append(blank_image)

        img_1, img_2, img_3, img_4, img_5, img_6 = images

        out = np.array(img_1.convert("RGB")).copy()

        img_1 = np.array(img_1.convert("RGB"))
        img_2 = np.array(img_2.convert("RGB"))
        img_3 = np.array(img_3.convert("RGB"))
        img_4 = np.array(img_4.convert("RGB"))
        img_5 = np.array(img_5.convert("RGB"))
        img_6 = np.array(img_6.convert("RGB"))

        combine_2_images(out, img_1, img_2, channel=0)
        combine_2_images(out, img_3, img_4, channel=1)
        combine_2_images(out, img_5, img_6, channel=2)

        Image.fromarray(out).save(f'./out_frames/out_{str(i+1).rjust(5, "0")}.png')
        images = []

    # write some white frames at the end to get the minimal video length to upload
    for ii in range(30):
        img_1[:,:,:] = 255
        Image.fromarray(img_1).save(f'./out_frames/out_{str(i+ii+2).rjust(5, "0")}.png')

import ffmpeg

(
    ffmpeg.input('./out_frames/*.png', pattern_type='glob', framerate=30)
    .output('out.mp4', preset="ultrafast", qp="0")
    .run()
)
