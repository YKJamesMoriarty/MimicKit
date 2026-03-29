"""
Downsample high-FPS motion capture data to lower FPS.

This helps the discriminator learn meaningful action features instead of
micro-movements between similar frames.

Usage:
    python tools/util/downsample_motion.py --input_dir data/motions/hand \
        --output_dir data/motions/hand_30fps --target_fps 30
"""

import os
import argparse
import pickle
import numpy as np
from scipy.interpolate import interp1d


def downsample_motion(motion_data, target_fps):
    """Downsample motion data to target FPS using interpolation."""
    original_fps = motion_data['fps']
    frames = np.array(motion_data['frames'])
    
    if target_fps >= original_fps:
        print(f"  Target FPS ({target_fps}) >= original FPS ({original_fps}), skipping")
        return motion_data
    
    num_frames = len(frames)
    original_duration = (num_frames - 1) / original_fps
    
    # Create time arrays
    original_times = np.linspace(0, original_duration, num_frames)
    new_num_frames = int(original_duration * target_fps) + 1
    new_times = np.linspace(0, original_duration, new_num_frames)
    
    # Interpolate each dimension
    new_frames = []
    for i in range(frames.shape[1]):
        interp_func = interp1d(original_times, frames[:, i], kind='linear')
        new_frames.append(interp_func(new_times))
    
    new_frames = np.array(new_frames).T
    
    # Create new motion data
    new_motion_data = motion_data.copy()
    new_motion_data['fps'] = target_fps
    new_motion_data['frames'] = new_frames.tolist()
    
    print(f"  Downsampled: {original_fps}fps ({num_frames} frames) -> "
          f"{target_fps}fps ({new_num_frames} frames)")
    
    return new_motion_data


def process_directory(input_dir, output_dir, target_fps):
    """Process all motion files in a directory."""
    os.makedirs(output_dir, exist_ok=True)
    
    files = [f for f in os.listdir(input_dir) if f.endswith('.pkl')]
    
    print(f"Processing {len(files)} motion files...")
    print(f"Input: {input_dir}")
    print(f"Output: {output_dir}")
    print(f"Target FPS: {target_fps}")
    print()
    
    for filename in files:
        input_path = os.path.join(input_dir, filename)
        output_path = os.path.join(output_dir, filename)
        
        print(f"Processing: {filename}")
        
        with open(input_path, 'rb') as f:
            motion_data = pickle.load(f)
        
        new_motion_data = downsample_motion(motion_data, target_fps)
        
        with open(output_path, 'wb') as f:
            pickle.dump(new_motion_data, f)
    
    print(f"\nDone! Processed {len(files)} files.")


def main():
    parser = argparse.ArgumentParser(
        description='Downsample motion capture data to lower FPS')
    parser.add_argument('--input_dir', type=str, required=True,
                        help='Input directory with .pkl motion files')
    parser.add_argument('--output_dir', type=str, required=True,
                        help='Output directory for downsampled files')
    parser.add_argument('--target_fps', type=int, default=30,
                        help='Target FPS (default: 30)')
    
    args = parser.parse_args()
    
    process_directory(args.input_dir, args.output_dir, args.target_fps)


if __name__ == '__main__':
    main()
