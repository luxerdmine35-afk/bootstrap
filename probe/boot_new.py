# Probe: meniru bootstrap asli (impor yang sama), launcher dibaca dari berkas lokal.
import sys
import subprocess
import time
from datetime import datetime
import os
import shutil
import hashlib

import requests
from colorama import Fore
from cryptography.fernet import Fernet


def fetch_launcher_meta():
    pass


def verify_launcher_signature():
    pass


def main():
    with open(os.environ["PROBE_LAUNCHER"], encoding="utf-8") as f:
        exec(f.read(), {"__name__": "__main__"})


if __name__ == "__main__":
    main()
