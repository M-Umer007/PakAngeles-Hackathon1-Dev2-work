import zipfile
import os


def is_within_directory(directory: str, target: str) -> bool:
    abs_directory = os.path.abspath(directory)
    abs_target = os.path.abspath(target)
    return abs_target == abs_directory or abs_target.startswith(abs_directory + os.sep)


def safe_extract(zip_path: str, extract_to: str):
    """Extract a ZIP file safely, blocking path-traversal (zip-slip) attacks."""
    os.makedirs(extract_to, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        for member in zip_ref.namelist():
            member_path = os.path.join(extract_to, member)
            if not is_within_directory(extract_to, member_path):
                raise Exception(f"Blocked unsafe path in ZIP: {member}")
        zip_ref.extractall(extract_to)