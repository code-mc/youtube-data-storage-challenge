import qrcode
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
max_size_bytes = 3391

shutil.rmtree("./out_frames", ignore_errors=True)
os.mkdir("out_frames")

with open("../../data.txt.zip", "rb") as inf:
    all_data = base45.b45encode(inf.read()).decode()
    # all_data = base64.b64encode(inf.read()).decode()

    with open("../../encoded_text.txt", "w+") as encodedtextfile:
        encodedtextfile.write(all_data)

    for i, chunk in enumerate(chunks(all_data, max_size_bytes)):
        print(chunk)

        qr = QRCode(
            version=40,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            border=5,
        )

        qr.add_data(chunk)
        img = qr.make_image()

        img.get_image().save(f'./out_frames/out_{str(i).rjust(5, "0")}.png')

import ffmpeg

(
    ffmpeg.input('./out_frames/*.png', pattern_type='glob', framerate=30)
    .output('out.mp4', preset="ultrafast", qp="0")
    .run()
)
