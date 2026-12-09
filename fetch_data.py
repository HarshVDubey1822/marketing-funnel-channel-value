"""Download the public dataset used by this project.

Dataset: Online Shoppers Purchasing Intention (12,330 sessions, 18 columns).
Source : UCI Machine Learning Repository, dataset 468
         https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset
Licence: Creative Commons Attribution 4.0 (CC BY 4.0), as stated on the UCI dataset page.
"""
import hashlib
import pathlib
import urllib.request
import zipfile

URL = "https://archive.ics.uci.edu/static/public/468/online+shoppers+purchasing+intention+dataset.zip"
DEST = pathlib.Path(__file__).resolve().parent / "data" / "online_shoppers_intention.csv"


def main():
    DEST.parent.mkdir(parents=True, exist_ok=True)
    if not DEST.exists():
        print("downloading", URL)
        zip_path = DEST.parent / "uci468.zip"
        urllib.request.urlretrieve(URL, zip_path)
        with zipfile.ZipFile(zip_path) as z:
            name = [n for n in z.namelist() if n.endswith(".csv")][0]
            with z.open(name) as src, open(DEST, "wb") as out:
                out.write(src.read())
        zip_path.unlink()
    raw = DEST.read_bytes()
    print("file  :", DEST)
    print("bytes :", len(raw))
    print("sha256:", hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
