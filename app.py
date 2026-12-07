import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPalette, QColor, QPixmap, QImage
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QFileDialog,
    QHBoxLayout,
    QVBoxLayout,
    QSlider,
    QPushButton, QComboBox,
)

from qimage_conversion import simulate, ColourVisionDeficiency

class Color(QWidget):
    def __init__(self, color):
        super().__init__()
        self.setAutoFillBackground(True)

        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor(color))
        self.setPalette(palette)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Colour Blindness Simulator")

        widget = QWidget()

        # Make file selection possible
        select_file = QPushButton("Select the file you want to simulate")
        select_file.released.connect(self.open_file_dialog)

        # Add the main 2 images (original and simulated one)
        side_by_side = QHBoxLayout()
        self.image1 = QLabel()
        self.image2 = QLabel()
        side_by_side.addWidget(self.image1)
        side_by_side.addWidget(self.image2)

        # Create interactable elements
        simulation_settings = QLabel("Simulation Settings")
        font = simulation_settings.font()
        font.setPointSize(20)
        simulation_settings.setFont(font)

        # Colour vision deficiency type
        cvd_type = QLabel("Colour Vision Deficiency Type")
        choice = QComboBox()
        choice.addItem("Protanomaly")
        choice.addItem("Deuteranomaly")
        choice.addItem("Tritanomaly")
        choice.setCurrentIndex(choice.findText("Protanomaly"))
        self.cvd_choice = ColourVisionDeficiency.protanomaly

        choice.currentTextChanged.connect(self.update_cvd_choice, Qt.ConnectionType.QueuedConnection)

        # Severity slider
        severity = QLabel("Severity")
        slider_full = QHBoxLayout(self)
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.percentage_value = QLabel("0%")

        self.slider.valueChanged.connect(self.set_percentage_value)
        self.slider.valueChanged.connect(self.update_simulated_image, Qt.ConnectionType.QueuedConnection)

        # Fill slider layout
        slider_full.addWidget(self.slider, 98)
        slider_full.addWidget(self.percentage_value, 2)

        # Set slider properties
        self.slider.setMinimum(0)
        self.slider.setMaximum(100)
        self.slider.setValue(0)
        self.slider.setSingleStep(1)

        # Fill vertical layout with constructed elements
        vbox = QVBoxLayout()
        vbox.addWidget(select_file, 2)
        vbox.addLayout(side_by_side, 50)
        vbox.addWidget(simulation_settings, 2)
        vbox.addWidget(cvd_type, 2)
        vbox.addWidget(choice, 2)
        vbox.addWidget(severity, 2)
        vbox.addLayout(slider_full)

        widget.setLayout(vbox)

        self.setCentralWidget(widget)

        self.image = None

    def open_file_dialog(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select an image",
            "",
            "Image Files (*.bmp *.gif *.jpg *.jpeg *.png *.pbm *.pgm *.ppm *.xbm *.xpm)"
        )

        # Check whether a file was selected
        if file_path:
            # Load image into QImage
            self.image = QImage(file_path)

            # Load image into QPixmap
            pixmap = QPixmap(self.image)

            # Display image in QLabel
            if not pixmap.isNull():
                self.image1.setPixmap(
                    pixmap.scaled(
                        self.image1.size(),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                )

                self.update_simulated_image()

    def update_cvd_choice(self, cvd_choice):
        if cvd_choice == "Protanomaly":
            self.cvd_choice = ColourVisionDeficiency.protanomaly
        elif cvd_choice == "Deuteranomaly":
            self.cvd_choice = ColourVisionDeficiency.deuteranomaly
        elif cvd_choice == "Tritanomaly":
            self.cvd_choice = ColourVisionDeficiency.tritanomaly

        self.update_simulated_image()

    def set_percentage_value(self, i):
        self.percentage_value.setText(f"{i}%")

    def update_simulated_image(self):
        if self.image is not None:
            severity = self.slider.value() / 100
            simulated_image = simulate(self.image, self.cvd_choice, severity)
            simulated_pixmap = QPixmap(simulated_image)

            self.image2.setPixmap(
                simulated_pixmap.scaled(
                    self.image2.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )


if __name__ == '__main__':

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    app.exec()