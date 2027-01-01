from __future__ import print_function

from fractions import Fraction


def parse_frame_rate(fps):
    """Keep decimal and fractional rates exact until choosing a frame."""
    parts = str(fps).split("/")
    try:
        if len(parts) == 1:
            rate = Fraction(parts[0])
        elif len(parts) == 2:
            rate = Fraction(parts[0]) / Fraction(parts[1])
        else:
            raise ValueError
    except (ValueError, ZeroDivisionError):
        raise ValueError("Invalid frame rate: {!r}".format(fps))
    if rate <= 0:
        raise ValueError("Frame rate must be positive")
    return rate


class FFMPEGTime:
    def __init__(self, timeStr, fps):
        self.parts = timeStr.split(":")
        self._seconds = Fraction(0)
        for part in self.parts:
            self._seconds = self._seconds * 60 + Fraction(part)
        self.setFPS(fps)

    def setFPS(self, fps):
        self._rate = parse_frame_rate(fps)
        self.fps = fps

    def getFrameNumber(self):
        return int(self._seconds * self._rate)

    def getSeekSeconds(self):
        """Seek just before the selected frame in a constant-rate video.

        FFmpeg discards frames before the seek time. Aim halfway between
        the previous and selected timestamps to tolerate rounding.
        """
        if self._seconds < 0:
            raise ValueError("Cannot seek before the start of the video")
        frame = self.getFrameNumber()
        if frame == 0:
            return 0.0
        return float(Fraction(2 * frame - 1, 2) / self._rate)
