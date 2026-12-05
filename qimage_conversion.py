import colour
from PyQt6.QtGui import QImage

from enum import Enum
import numpy as np

from simulation import simulate_image

def qimage_to_numpy(image: QImage) -> np.ndarray:
    image = image.convertToFormat(QImage.Format.Format_RGB888)

    width = image.width()
    height = image.height()

    ptr = image.bits()
    ptr.setsize(image.sizeInBytes())

    arr = np.frombuffer(ptr, np.uint8)

    # Account for row padding (bytesPerLine)
    arr = arr.reshape((height, image.bytesPerLine()))

    arr = arr[:, :width * 3].reshape((height, width, 3))

    return arr.copy()

class ColourVisionDeficiency(Enum):
    protanomaly = 0
    deuteranomaly = 1
    tritanomaly = 2

def simulate(qimage: QImage, type: ColourVisionDeficiency, severity: float) -> QImage:
    assert 0. <= severity <= 1., "Severity must be between 0 and 1"

    # Retrieve raw image from qimage
    raw_image = qimage_to_numpy(qimage)

    # Set type of colour vision deficiency
    colour_vision_deficiency = "Deuteranomaly"

    if type == ColourVisionDeficiency.protanomaly:
        colour_vision_deficiency = "Protanomaly"
    elif type == ColourVisionDeficiency.tritanomaly:
        colour_vision_deficiency = "Tritanomaly"

    # Get the Machado simulation matrix
    matrix = colour.matrix_cvd_Machado2009(
        colour_vision_deficiency,
        severity
    )

    # Simulate the image using given parameters
    simulated_array = simulate_image(raw_image, matrix)

    # Construct QImage
    height, width, _ = simulated_array.shape

    qimage = QImage(
        simulated_array.data,
        width,
        height,
        simulated_array.strides[0],
        QImage.Format.Format_RGB888
    ).copy()

    return qimage
