import json
import os
from datetime import datetime

import numpy as np


def save_named_arrays(save_dict, metadata, base_dir="experiment_data"):
    """
    Save a dictionary of named arrays and associated metadata.

    Args:
        save_dict (dict): Dictionary with string keys and numpy arrays.
        metadata (dict): Metadata dictionary to save.
        base_dir (str): Where to store the results.

    Returns:
        str: Path to saved folder.
    """
    # Create timestamped folder
    now = datetime.now()
    date_folder = now.strftime("%Y-%m-%d")
    time_folder = now.strftime("%H-%M-%S")
    save_path = os.path.join(base_dir, date_folder, time_folder)
    os.makedirs(save_path, exist_ok=True)

    # Save arrays
    npz_path = os.path.join(save_path, "data.npz")
    np.savez_compressed(npz_path, **save_dict)

    # Store metadata (including keys in save_dict)
    metadata_to_save = {"keys": list(save_dict.keys()), **metadata}

    json_path = os.path.join(save_path, "metadata.json")
    with open(json_path, "w") as f:
        json.dump(metadata_to_save, f, indent=4)

    print(f"Saved to: {save_path}")
    return save_path


def load_named_arrays(timestamp, base_dir="experiment_data"):
    """
    Load saved arrays and metadata using a timestamp.

    Args:
        timestamp (str): Format 'YYYY-MM-DD/HH-MM-SS'
        base_dir (str): Base path to saved data.

    Returns:
        dict: {
            'arrays': dict of named arrays,
            'metadata': dict
        }
    """
    folder_path = os.path.join(base_dir, timestamp)
    npz_path = os.path.join(folder_path, "data.npz")
    json_path = os.path.join(folder_path, "metadata.json")

    if not os.path.exists(npz_path) or not os.path.exists(json_path):
        raise FileNotFoundError(f"Data or metadata not found at: {folder_path}")

    # Load arrays
    loaded = np.load(npz_path)
    arrays = {key: loaded[key] for key in loaded.files}

    # Load metadata
    with open(json_path, "r") as f:
        metadata = json.load(f)

    return {"arrays": arrays, "metadata": metadata}
