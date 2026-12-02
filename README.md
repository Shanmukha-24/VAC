# Virtual Air Canvas Using Python and OpenCV

<div align="center">

**Draw in the air using a colored object and your webcam.**

[Features](#features) · [How It Works](#how-it-works) · [Installation](#installation) · [Usage](#usage) · [Screenshots](#screenshots) · [Documentation](#project-documentation)

</div>

## Overview

Virtual Air Canvas is an interactive computer-vision application that allows a user to draw in free space using a colored marker or object. The webcam tracks the marker, converts each frame to the HSV color space, detects the marker, and draws the detected movement on a digital canvas.

The project uses no touch surface, stylus, glove, or physical drawing tablet. The marker is detected in real time by OpenCV, while NumPy and Python manage the frame data, canvas, and drawing points.

## Features

- Real-time colored-marker detection using a webcam
- Blue, green, red, and yellow drawing tools
- Adjustable HSV marker calibration
- Adjustable brush size
- One-click clear toolbar
- Keyboard controls for clearing and saving
- Morphological mask processing with erosion, opening, and dilation
- Multiple OpenCV windows for tracking, painting, and mask preview
- Configurable camera index and drawing output path

## How It Works

1. **Capture the frame** - The webcam captures live video and the frame is flipped horizontally.
2. **Convert to HSV** - BGR frames are converted to HSV color space for more reliable color detection.
3. **Calibrate the marker** - HSV trackbars set the lower and upper marker-color ranges.
4. **Create a mask** - Pixels matching the selected HSV range become a binary marker mask.
5. **Clean the mask** - Erosion, morphological opening, and dilation remove noise and strengthen the detected region.
6. **Find the contour** - OpenCV finds the largest marker contour and calculates its center.
7. **Select or draw** - Moving the marker into the toolbar changes colors or clears the canvas. Moving below the toolbar records drawing points.
8. **Save or quit** - Press `S` to save the drawing or `Q` to close the application.

## Technology Stack

| Technology | Purpose |
|---|---|
| **Python 3.10+** | Application logic and project entry point |
| **OpenCV** | Webcam capture, HSV conversion, masks, contours, and drawing |
| **NumPy** | Image arrays and HSV range values |
| **deque** | Efficient storage of recent drawing coordinates |
| **Windows Webcam** | Real-time marker and hand movement input |

## System Architecture

<p align="center">
  <img src="docs/images/page-1.png" alt="General architecture diagram" width="850">
</p>

The application uses NumPy and OpenCV inside a Python program. It creates a live tracking frame, an HSV mask window, and a paint canvas. Marker movement is detected from the webcam and transformed into drawing points on the canvas.

## Installation

### Requirements

- Windows 10 or later
- Python 3.10 or later
- A working webcam
- A colored marker or bottle cap

### Setup

Open a terminal inside the project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Usage

Start the application with:

```powershell
python main.py
```

### First-time calibration

1. Hold the colored marker in front of the webcam.
2. Open the **Marker Calibration** window.
3. Adjust the lower and upper HSV values until the marker is visible clearly in the **Marker Mask** window.
4. Adjust **Brush Size** if needed.
5. Move the marker below the toolbar to begin drawing.

### Toolbar

| Marker Position | Action |
|---|---|
| **CLEAR** | Clears the complete canvas |
| **BLUE** | Switches to blue ink |
| **GREEN** | Switches to green ink |
| **RED** | Switches to red ink |
| **YELLOW** | Switches to yellow ink |

### Keyboard Controls

| Key | Action |
|---|---|
| `Q` | Quit the application |
| `C` | Clear the canvas |
| `S` | Save the canvas as a PNG image |

### Command-Line Options

Use another webcam by passing its camera index:

```powershell
python main.py --camera 1
```

Choose a custom save location:

```powershell
python main.py --save outputs/my-drawing.png
```

If `--save` is not specified, drawings are stored at `outputs/drawing.png`.

## Project Structure

```text
VAC/
├── main.py                 # Application entry point and event loop
├── config.py               # Canvas dimensions and HSV defaults
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── docs/
│   └── images/             # Images extracted from the project report
├── .gitignore              # Files excluded from version control
└── outputs/                # Saved drawings
```

## Screenshots

### Canvas Window

The application creates separate paint and tracking windows with clear, blue, green, red, and yellow controls.

<p align="center">
  <img src="docs/images/page-7.png" alt="Canvas window creation" width="850">
</p>

### Object Detection

The selected blue object is detected by the webcam and represented by the marker overlay.

<p align="center">
  <img src="docs/images/page-8.png" alt="Colored object detection" width="850">
</p>

### Drawing on the Canvas

Marker movement is captured and displayed in the paint window.

<p align="center">
  <img src="docs/images/page-9.png" alt="Drawing on the virtual canvas" width="850">
</p>

## Project Documentation

The mini-project report includes the system design and UML models:

| Diagram | Preview |
|---|---|
| **Architecture Diagram** | [Architecture](docs/images/page-1.png) |
| **Data Flow Diagram** | [Data flow](docs/images/page-2.png) |
| **Class Diagram** | [Class diagram](docs/images/page-3.png) |
| **Use Case Diagram** | [Use case](docs/images/page-4.png) |
| **Activity Diagram** | [Activity](docs/images/page-5.png) |
| **Sequence Diagram** | [Sequence](docs/images/page-6.png) |

## Advantages

- No keyboard, stylus, pen, glove, or touch surface is required for drawing.
- The colored marker can be tracked continuously in real time.
- Multiple colors are available with on-screen selection.
- The webcam can be used with an ordinary PC or laptop.
- OpenCV provides fast, lightweight image processing.

