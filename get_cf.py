import urllib.request
import os
import tarfile

url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-darwin-amd64.tgz"
filename = "cloudflared.tgz"
print("Downloading...")
urllib.request.urlretrieve(url, filename)
print("Extracting...")
with tarfile.open(filename, "r:gz") as tar:
    tar.extractall()
os.chmod("cloudflared", 0o755)
print("Done!")
