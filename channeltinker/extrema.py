"""Select brightness extremes without changing the source image."""


def select_darkest_lightest(cti):
    """Return the first darkest and lightest visible pixels, in that order.

    Each result is ((x, y), original_color), or None if no pixel is
    visible. Scan left to right, top to bottom. Compare RGB channels
    equally as in convert_depth, without rounding or changing their
    scale. Ignore fully transparent pixels and exclude alpha from the
    brightness calculation.

    Accept PIL grayscale, RGB and RGBA images or a compatible
    ChannelTinkerInterface. Convert indexed images to RGB(A) first.
    """
    width, height = cti.size
    if not width or not height:
        return None, None

    # GimpCTI returns floating-point RGBA even without band metadata.
    bands = cti.getbands()
    mode = ''.join(bands) if bands is not None else 'RGBA'
    if mode not in ('1', 'L', 'LA', 'I', 'F', 'RGB', 'RGBA'):
        raise ValueError("Convert the image to grayscale, RGB or RGBA")

    has_alpha = mode in ('LA', 'RGBA')
    rgb = mode in ('RGB', 'RGBA')
    darkest = lightest = None
    low = high = None
    for y in range(height):
        for x in range(width):
            color = cti.getpixel((x, y))
            if has_alpha and color[-1] == 0:
                continue
            if rgb:
                # The sum orders colors exactly as their arithmetic mean.
                level = sum(color[:3])
            elif mode == 'LA':
                level = color[0]
            else:
                level = color
            if low is None or level < low:
                low = level
                darkest = ((x, y), color)
            if high is None or level > high:
                high = level
                lightest = ((x, y), color)
    return darkest, lightest
