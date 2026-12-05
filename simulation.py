import numpy as np


def simulate_image(image_array, simulation_matrix) -> np.ndarray:
    """
    image_array: H x W x 3 uint8 sRGB image
    simulation_matrix: 3 x 3 composite CVD matrix
    """

    # Convert to floating point [0, 1]
    rgb = image_array.astype(np.float32) / 255.0

    # Decode sRGB gamma
    linear_rgb = np.where(
        rgb <= 0.04045,
        rgb / 12.92,
        ((rgb + 0.055) / 1.055) ** 2.4
    )

    # Apply simulation matrix
    simulated = linear_rgb @ simulation_matrix.T

    # Handle out-of-gamut values
    simulated = np.clip(simulated, 0.0, 1.0)

    # Encode sRGB gamma
    encoded = np.where(
        simulated <= 0.0031308,
        simulated * 12.92,
        1.055 * simulated ** (1 / 2.4) - 0.055
    )

    # Convert to 8-bit
    output: np.ndarray = np.round(encoded * 255).astype(np.uint8)

    return output