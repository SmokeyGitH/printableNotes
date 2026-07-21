# 📚 Dark-Mode Coaching Note PDF Converter

A lightweight Python Web UI tool designed to convert dark-background lecture slides and handwritten coaching notes into clean, print-friendly PDFs. 

It eliminates color-fringe artifacts, converts black backgrounds into pure white, and optimizes image compression so output files remain small ($2–5\text{ MB}$) for easy storing and printing.

---

## ✨ Features

* **Dual Processing Modes:**
  * **Pure Black & White (Recommended):** Detects dark backgrounds, converts them to pure white, and turns all handwritten strokes into crisp dark black—eliminating color fringes and saving toner.
  * **Negative / Inverted:** Classic full-color negative inversion ($RGB \to 255-RGB$).
* **Ultra-Compressed Output:** Utilizes true grayscale encoding and optimized JPEG streaming to shrink files by up to $95\%$ compared to uncompressed renders.
* **Batch Processing:** Drag and drop individual PDF files or convert entire folders at once.
* **User-Friendly Web Interface:** Built with Gradio for a seamless browser-based experience.
* **Customizable Resolution:** Adjustable DPI slider ($100–300\text{ DPI}$) to balance visual clarity and file size.

---

## 🛠️ Installation Guide

### Prerequisites
Make sure you have **Python 3.8** or higher installed on your system.

### 1. Clone or Download the Repository
Clone this repository or create a new folder on your computer:
```bash
git clone [https://github.com/your-username/dark-mode-note-converter.git](https://github.com/your-username/dark-mode-note-converter.git)
cd dark-mode-note-converter
```
Create a Virtual Environment (Optional, but recommended)
Bash

# On Windows
```
python -m venv venv
venv\Scripts\activate
```

# On macOS/Linux
```
python3 -m venv venv
source venv/bin/activate
```
3. Install Dependencies

Save the dependencies below into a file named requirements.txt and run:
```
pip install -r requirements.txt
```
📋 requirements.txt

Plaintext
```
PyMuPDF
Pillow
numpy
gradio
```
🚀 Usage
    Create a file named main.py and paste the Python code below into it.
    Launch the application:

```
 python main.py
```
Open your browser at http://127.0.0.1:7860.
Upload your dark-mode PDFs, choose your desired mode, and click Convert & Compress PDFs.
