# Run: pip install cryptography   then   python encrypt_photos.py
import glob
import hashlib
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

password = input("Choose a password: ")

for path in sorted(glob.glob("photo*.jpeg")):
    salt, iv = os.urandom(16), os.urandom(12)
    key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000, 32)

    with open(path, "rb") as f:
        data = f.read()

    out = path.replace(".jpeg", ".enc")
    with open(out, "wb") as f:
        f.write(salt + iv + AESGCM(key).encrypt(iv, data, None))

    print(f"Done: {out} created")