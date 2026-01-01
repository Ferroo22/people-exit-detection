from google.cloud import storage
from google.oauth2 import service_account
from datetime import timedelta
import os

_client = None


def get_storage_client():
    global _client

    if _client is not None:
        return _client

    credentials_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not credentials_path:
        raise RuntimeError("GOOGLE_APPLICATION_CREDENTIALS not set")

    credentials = service_account.Credentials.from_service_account_file(
        credentials_path
    )

    _client = storage.Client(credentials=credentials)
    return _client


def generate_signed_url(bucket_name: str, blob_path: str, minutes=15):
    client = get_storage_client()

    bucket = client.bucket(bucket_name)
    blob = bucket.blob(blob_path)

    return blob.generate_signed_url(
        expiration=timedelta(minutes=minutes),
        method="GET",
    )
