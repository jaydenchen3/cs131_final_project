# CS 131 Final Project

This repository contains the code for the CS131 final project for Jayden Chen. The project centers around creating an automated bow hold detector using various computer vision techniques include deep learning and pose detection.

## Pipelines Module

The pipelines directory contains the dataset processing and feature extraction logic.

cropping.py:
- Crops images around right hand based on landmarks.

dataset.py:
- Restructures images as tensorflow dataset file structure.
  
extraction_frames.py:
- Handles frame-by-frame extraction from video data for landmark detection.

extraction_time.py:
- Handles timestamp based extraction from video data for landmark detection.

labelling.py:
- Creates excel file based off of image folder.

landmark.py
- Saves landmarks for given images in excel file

hand_landmarker.task
- Pretrained mediapipe task file for hand landmark detection.

pose_landmarker_full.task
- Full-body pose landmark detection task file.

relabel.py
- Streamlit app for labeling / relabeling dataset.

## Training Module

The training directory contains Jupyter notebooks for experimenting with different model architectures.

CovNet
- covnet.ipynb

Deep Neural Network
- deepnet.ipynb

ResNet
- resnet.ipynb