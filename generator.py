import qrcode
from PIL import Image

# Attempt to load styled modules from qrcode
try:
    from qrcode.image.styledpil import StyledPilImage
    from qrcode.image.styles.moduledrawers import (
        SquareModuleDrawer,
        RoundedModuleDrawer,
        CircleModuleDrawer,
        GappedSquareModuleDrawer
    )
    from qrcode.image.styles.colormasks import SolidColorMask
    STYLED_PIL_AVAILABLE = True
except ImportError:
    STYLED_PIL_AVAILABLE = False

def hex_to_rgb(hex_str):
    """Converts hex color string to RGB tuple."""
    hex_str = hex_str.strip().lstrip('#')
    if not hex_str:
        return (0, 0, 0)
    try:
        if len(hex_str) == 3:
            hex_str = ''.join([c*2 for c in hex_str])
        return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))
    except ValueError:
        return (0, 0, 0)

def generate_qr_code(payload, fg_color_hex, bg_color_hex, shape_style="Square"):
    """Generates a QR code PIL image using payload, colors, and module drawer styling."""
    if not payload:
        return None

    # Construct standard qr
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4
    )
    qr.add_data(payload)
    qr.make(fit=True)

    # Convert hex values to RGB
    fg_rgb = hex_to_rgb(fg_color_hex)
    bg_rgb = hex_to_rgb(bg_color_hex)

    # Determine module style if StyledPilImage is available
    if STYLED_PIL_AVAILABLE:
        if shape_style == "Rounded":
            drawer = RoundedModuleDrawer()
        elif shape_style == "Dots / Circle":
            drawer = CircleModuleDrawer()
        elif shape_style == "Gapped Square":
            drawer = GappedSquareModuleDrawer()
        else:
            drawer = SquareModuleDrawer()

        # Generate styled PIL image
        qr_image = qr.make_image(
            image_factory=StyledPilImage,
            module_drawer=drawer,
            color_mask=SolidColorMask(back_color=bg_rgb, front_color=fg_rgb)
        )
    else:
        # Fallback to standard color generation if imports failed
        qr_image = qr.make_image(
            fill_color=fg_color_hex if fg_color_hex else "black",
            back_color=bg_color_hex if bg_color_hex else "white"
        )
        
    return qr_image
