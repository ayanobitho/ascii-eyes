# Run once on your computer:  pip install cryptography   then   python encrypt.py
import hashlib
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM 

password = input("Choose a password: ")
salt, iv = os.urandom(16), os.urandom(12)
key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000, 32)

with open("input.mp4", "rb") as f:
    data = f.read()
with open("video.enc", "wb") as f:
    f.write(salt + iv + AESGCM(key).encrypt(iv, data, None))

print("Done: video.enc created") 
