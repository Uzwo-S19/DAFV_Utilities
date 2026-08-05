import os
import hashlib
import json
import logging
from typing import Dict, List, Optional

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class FileVerifier:
    """
    Utility class for automated file validation, header checking,
    and cryptographic checksum verification.
    """
    
    ALLOWED_EXTENSIONS = {'.csv', '.json', '.txt', '.xlsx'}
    
    def __init__(self, target_directory: str):
        self.target_directory = target_directory

    def calculate_sha256(self, file_path: str) -> str:
        """Calculate the SHA-256 checksum of a file."""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def validate_format(self, file_name: str) -> bool:
        """Check if file extension is within allowed formats."""
        _, ext = os.path.splitext(file_name)
        return ext.lower() in self.ALLOWED_EXTENSIONS

    def verify_directory(self) -> List[Dict[str, str]]:
        """Scan directory and generate integrity manifest."""
        results = []
        if not os.path.exists(self.target_directory):
            logging.error(f"Directory {self.target_directory} does not exist.")
            return results

        logging.info(f"Starting verification scan in: {self.target_directory}")
        for root, _, files in os.walk(self.target_directory):
            for file in files:
                file_path = os.path.join(root, file)
                is_valid_ext = self.validate_format(file)
                
                file_info = {
                    "filename": file,
                    "path": file_path,
                    "valid_extension": is_valid_ext,
                    "sha256": self.calculate_sha256(file_path) if is_valid_ext else "N/A",
                    "status": "PASSED" if is_valid_ext else "FLAGGED_INVALID_FORMAT"
                }
                results.append(file_info)
                logging.info(f"Processed: {file} | Status: {file_info['status']}")

        return results

if __name__ == "__main__":
    # Example usage: scan current working directory or subfolder
    verifier = FileVerifier(target_directory="./sample_files")
    report = verifier.verify_directory()
    
    # Save verification report
    with open("verification_manifest.json", "w") as f:
        json.dump(report, f, indent=4)
    print("\n[+] Verification complete. Output saved to verification_manifest.json")