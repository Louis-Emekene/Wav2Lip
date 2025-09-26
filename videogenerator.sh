#!/bin/bash
set -e  # stop if any command fails

# Run inference
python inference.py \
    --checkpoint_path checkpoints/wav2lip.pth \
    --face inputs/img.jpg \
    --audio inputs/audio.mp3

# Add date overlay
python add_date.py
