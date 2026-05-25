# CS 131 Final Project

This repository contains the code for the CS131 final project for Jayden Chen. The project centers around creating an automated bow hold detector using various computer vision techniques include deep learning and pose detection.

## Pipelines Module

The pipelines directory contains the dataset processing and feature extraction logic.

dataset.py:
- Restructures images as tensorflow dataset file structure.
  
extraction_frames.py:
- Handles frame-by-frame extraction from video data for landmark detection.

extraction_time.py:
- Handles timestamp based extraction from video data for landmark detection.

landmark.py
- Saves landmarks for given images in excel file

hand_landmarker.task
- Pretrained mediapipe task file for hand landmark detection.

pose_landmarker_full.task
- Full-body pose landmark detection task file.

relabel.py
- Streamlit app for labeling / relabeling dataset.

## Training Module

The training directory contains Jupyter notebooks for experimenting with different model architectures. The metadata file also provides the added option of inputting additional features (song speed, character, etc.) in addition to the landmarks / images to assist in detection.

CovNet
- covnet.ipynb
- covnet_metadata.ipynb

Deep Neural Network
- deepnet.ipynb
- deepnet_metadata.ipynb

ResNet
- resnet.ipynb
- resnet_metadata.ipynb
