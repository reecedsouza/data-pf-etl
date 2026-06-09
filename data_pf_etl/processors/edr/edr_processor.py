# edr_processor.py

import os
import urllib.request
import zipfile
import stat

def ensure_rclone():
    rclone_path = "/tmp/rclone"

    if os.path.exists(rclone_path):
        return rclone_path

    archive_path = "/tmp/rclone.zip"

    urllib.request.urlretrieve(
        "https://downloads.rclone.org/rclone-current-linux-amd64.zip",
        archive_path,
    )

    with zipfile.ZipFile(archive_path) as archive:
        binary = next(
            member
            for member in archive.namelist()
            if member.endswith("/rclone")
        )

        with archive.open(binary) as src, open(rclone_path, "wb") as dst:
            dst.write(src.read())

    os.chmod(
        rclone_path,
        stat.S_IRUSR
        | stat.S_IWUSR
        | stat.S_IXUSR
        | stat.S_IRGRP
        | stat.S_IXGRP
        | stat.S_IROTH
        | stat.S_IXOTH,
    )

    return rclone_path

def build_env(creds):
    env = os.environ.copy()

    env["RCLONE_CONFIG_MYBLOB_TYPE"] = "azureblob"
    env["RCLONE_CONFIG_MYBLOB_ACCOUNT"] = creds["STORAGE_ACCOUNT_NAME"]
    env["RCLONE_CONFIG_MYBLOB_TENANT"] = creds["TENANT_ID"]
    env["RCLONE_CONFIG_MYBLOB_CLIENT_ID"] = creds["CLIENT_ID"]
    env["RCLONE_CONFIG_MYBLOB_CLIENT_SECRET"] = creds["CLIENT_SECRET"]

    return env