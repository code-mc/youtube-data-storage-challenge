# YouTube Data Storage Challenge - Bee Movie Script

## The Challenge and How To Participate

Inspired by the following youtube video by Brandon Li which showcases a hand-written c++
implementation to encode the bee movie script into a youtube video to then
successfully decode it back into the original text by using the compressed
version stored by youtube.

Inspiration credit: https://www.youtube.com/watch?v=l03Os5uwWmk

Your challenge is to do the same, using your programming language of choice
and libraries of choice. The rules are simple:

* You can either use the zip file included in this repo as your source or
  the plain text version of the movie script. Whichever works best for your
  encoding method. (`data.txt` or `data.txt.zip`)
* The created video should be uploaded to youtube and downloaded using the
  `yt-dlp` python package.
* You can use any of the supported formats by `yt-dlp` to download your video.
* You can use any resolution supported by `yt-dlp` for your downloaded video.
* Your decoding script has to directly decode the downloaded youtube video.

You can open a PR with your own submission, or open an issue with the explanation
of your solution and a link to your own repository to reproduce.
I will add any verified solutions that are noteworthy (does not have to be better,
originality also counts!) to the leaderboard below.

Good luck!

## Leaderboard

1. **code-mc** - `yt-dlp` video size `161.613 bytes`
2. **Brandon Li** - `yt-dlp` video size `1020KB`

## My own solutions explained

For my own solution which I added when I created this repo, I used 3
different methods. Each of these methods use QR codes as video frames with
slightly different approaches:

### Solution `src/01_black_and_white`

This is my best performing solution, it uses simple black and white QR
codes with Medium error correction and base45 encoded strings to store
the data. Base45 was used as it is the most compact non-binary storage
format for QR codes when you want to store binary data.

I unfortunately did not succeed to correctly decode a binary encoded QR code
using any of the mainstream python libraries. But even
if that would have worked it still would have produced the same number
of video frames, so it is very unlikely to improve this specific approach.

The original zip file is split up in chunks of 3391 bytes which is the
current maximum for the largest possible QR code (version 40) with the chosen
error correction.
This produces QR codes of a size of 1870x1870 pixels, hence a video of
the same format.

In total this produces 10 QR codes, so 10 frames of video.

You can view the resulting video here: https://youtube.com/shorts/A_MWZCaxirg

The most interesting aspect of this solution is the extreme redundancy
of QR codes, where although these are 1870x1870 pixels in size, I could
still correctly decode the compressed version from youtube in a size as 
small as 360x360! So in case you want to take on this challenge yourself,
it might be interesting to also try downloading smaller versions of the same
video.

The smallest size and format was 360x360 mp4 (`-f 134`).

### Solution `src/02_rgb_1_code_per_channel`

This was my second attempt. In this version I'm batching the generated QR
codes in groups of 3. Each of the 3 codes is added to a separate channel
of the resulting RGB image. This leads to very colorful rainbow QR codes
that can be decoded by simply reading a single channel at a time and parsing
that using a QR code decoder.

Interestingly the channels were getting swapped around in order during the
encoding of the video, I worked around this issue by simply prepending the
index to each chunk. So the first chunk would start with the character `0`,
the second with `1` and the last with `2`. The decoding script simply pops
the first character from the decoded output to determine the order in which
it should construct the final base45 string.

Due to the reduced compression efficiency of a color video VS a simply black
and white video, this method ended up producing larger video files when
downloaded from youtube.

The smallest size and format was 720x720 mp4 (`-f 136`) clocking in at 289KB.

Resulting video: https://youtube.com/shorts/sWsq19jk36Y

### Solution `src/03_rgb_2_codes_per_channel`

This was my final attempt. In this version I'm batching the generated QR
codes in groups of 6. 2 codes are used per channel of the resulting RGB image. 
The codes in each channel are encoded using 4 different integer values to
represent the 4 different pixel combinations of the 2 codes: both off, first on
and second off, first off and second on, both on. The used pixel values were
0, 85, 170 and 255 to get as much spread in between the pixel values as possible.

Decoding is a bit more involved as we now can't simply load the image channel
per channel and directly feed it to a QR decoder, but we rather have to use
threshold values to determine if a pixel is black or white. This ended up
requiring very large tolerances, so I simply put the error to 40 which is just
under half way between 2 consecutive values.

To correctly determine the order of the decoded codes in a single frame, the
same technique was used where I prefixed each code's data with the index of
the chunk of data.

While it produced smaller video files due to the lower amount of frames than
the first color video attempt, it still did not perform as good as the black and
white version.

And even worse: once uploaded and downloaded from youtube, the pixels were too
compressed even in the largest downloadable size. I might be able to get it working
by exporting to an uncompressed file format like avi but I doubt this would be
able to beat the black and white version anyways.

Resulting video: https://youtube.com/shorts/z8vI65V0RsY