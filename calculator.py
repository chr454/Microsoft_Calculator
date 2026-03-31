# calculator.py
# Core calculation logic for microscope size calculator
# Used by both GUI (gui.py) and Web App (app.py)

MICROSCOPE_MAGNIFICATIONS = {
    "Light Microscope (40x)": 40,
    "Light Microscope (100x)": 100,
    "Light Microscope (400x)": 400,
    "Light Microscope (1000x)": 1000,
    "Scanning Electron Microscope (SEM) - 500x": 500,
    "Scanning Electron Microscope (SEM) - 5000x": 5000,
    "Scanning Electron Microscope (SEM) - 50000x": 50000,
    "Transmission Electron Microscope (TEM) - 10000x": 10000,
    "Transmission Electron Microscope (TEM) - 100000x": 100000,
    "Transmission Electron Microscope (TEM) - 500000x": 500000,
    "Fluorescence Microscope (20x)": 20,
    "Fluorescence Microscope (60x)": 60,
    "Confocal Microscope (40x)": 40,
    "Confocal Microscope (100x)": 100,
    "Stereo Microscope (10x)": 10,
    "Stereo Microscope (45x)": 45,
    "Phase Contrast Microscope (100x)": 100,
    "Phase Contrast Microscope (400x)": 400,
}

UNIT_CONVERSIONS = {
    "nm (nanometers)":    {"symbol": "nm",  "factor": 1e9},
    "µm (micrometers)":   {"symbol": "µm",  "factor": 1e6},
    "mm (millimeters)":   {"symbol": "mm",  "factor": 1e3},
    "cm (centimeters)":   {"symbol": "cm",  "factor": 1e2},
    "m (meters)":         {"symbol": "m",   "factor": 1.0},
}

# Input (measured) size is assumed to be in millimetres (mm on the image/slide)
INPUT_UNIT_TO_METERS = 1e-3  # 1 mm = 0.001 m


def calculate_real_size(measured_size_mm: float, microscope_type: str, output_unit: str) -> dict:
    """
    Calculate the real-life size of a specimen from its microscope image size.

    Args:
        measured_size_mm: Size as measured on the image/slide in mm
        microscope_type: Key from MICROSCOPE_MAGNIFICATIONS
        output_unit: Key from UNIT_CONVERSIONS

    Returns:
        dict with keys: real_size, unit_symbol, magnification, formula_str
    """
    if microscope_type not in MICROSCOPE_MAGNIFICATIONS:
        raise ValueError(f"Unknown microscope type: {microscope_type}")
    if output_unit not in UNIT_CONVERSIONS:
        raise ValueError(f"Unknown output unit: {output_unit}")
    if measured_size_mm <= 0:
        raise ValueError("Measured size must be greater than zero.")

    magnification = MICROSCOPE_MAGNIFICATIONS[microscope_type]
    real_size_m = (measured_size_mm * INPUT_UNIT_TO_METERS) / magnification

    unit_info = UNIT_CONVERSIONS[output_unit]
    real_size_converted = real_size_m * unit_info["factor"]

    formula_str = (
        f"Real Size = Measured Size ÷ Magnification\n"
        f"         = {measured_size_mm} mm ÷ {magnification}\n"
        f"         = {real_size_m:.6e} m\n"
        f"         = {real_size_converted:.6g} {unit_info['symbol']}"
    )

    return {
        "real_size": real_size_converted,
        "unit_symbol": unit_info["symbol"],
        "magnification": magnification,
        "formula_str": formula_str,
        "real_size_m": real_size_m,
    }
