# Prokudin-Gorskii Color Image Reconstruction

**COMS 4732 – Computer Vision | Assignment 1**

This project implements an automated system for reconstructing color images from the digitized glass plate negatives of **Sergei Mikhailovich Prokudin-Gorskii (1863–1944)**.

Each source image contains three vertically stacked monochrome channels captured through **Blue, Green, and Red filters**. The goal is to align these channels accurately and combine them into a single RGB image, even for high-resolution scans with large spatial misalignments and significant intensity differences across channels.

---

## ✨ Key Features

* **Multi-Scale Image Pyramid**
  Efficient coarse-to-fine alignment for high-resolution `.tif` images (often >3000px), enabling large displacement recovery.

* **Sobel Gradient–Based Alignment**
  Aligns **structural edges** instead of raw intensities, making the method robust to drastic brightness differences between color channels (e.g., *Emir of Bukhara*).

* **Multiple Similarity Metrics**
  Supports:

  * **Normalized Cross-Correlation (NCC)**
  * **Sum of Squared Differences (L2)**

* **Automated Batch Processing**
  Processes mixed JPEG and TIFF datasets in a single run.

* **Edge Artifact Mitigation**
  Crops a **15% border** during scoring to avoid glass plate edges and scanning artifacts from biasing alignment.

---

## 🛠️ Prerequisites

* Python 3.x
* NumPy
* OpenCV (`opencv-python`)

Install dependencies:

```bash
pip install numpy opencv-python
```

---

## 📁 Project Structure

```
.
├── aligner.py      # Core alignment logic (pyramids, Sobel features, NCC/L2)
├── run_all.py      # Batch processing script
├── index.html      # Visual report with results and offsets
├── README.md       # Project documentation
├── coms4732_hw1_data/           # Input .jpg and .tif files
└── output/         # Reconstructed color images
```

---

## ▶️ Usage

### Run the Full Pipeline

Processes:

* JPEG images using **single-scale alignment**
* TIFF images using **multi-scale pyramid alignment**

```bash
python run_all.py
```

### What the Script Does

1. Scans all images in the `data/` directory
2. Computes optimal `(dx, dy)` offsets for **Green** and **Red** channels relative to **Blue**
3. Saves reconstructed RGB images to `output/`
4. Prints displacement vectors to the console

---

## 🧠 Algorithm Overview

### Sobel Edge Features

Pixel-based matching often fails when the same object appears with different intensities across channels.
This implementation converts each channel into an **edge magnitude map** using Sobel operators:

```
Magnitude = sqrt(Gx² + Gy²)
```

By aligning these edge maps, the algorithm matches **scene geometry** rather than raw brightness values, greatly improving robustness.

---

### Multi-Scale Image Pyramid

1. Recursively downsample the image until the smallest dimension is below 200 pixels
2. Perform an exhaustive search (±15 pixels) at the coarsest level using **NCC**
3. Propagate the estimated offset upward, doubling it at each pyramid level
4. Refine alignment at each level with a local search (±4 pixels)

This approach efficiently recovers large displacements while maintaining precision.

---

## ⚡ Performance

| Image Type | Average Time             |
| ---------- | ------------------------ |
| JPEG       | ~0.5 seconds per image   |
| TIFF       | ~20–30 seconds per image |

* Performance depends on resolution and number of pyramid levels
* Minor color fringing may remain in regions with motion (e.g., water, foliage), due to the sequential capture process rather than alignment errors

---

## 📚 Acknowledgments

Image data courtesy of the
**Library of Congress – Prokudin-Gorskii Collection**

---

