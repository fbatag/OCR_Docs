
import os
import time
import logging
import requests
from google.cloud import storage
from google.auth import default
from google.auth.transport.requests import Request

logging.basicConfig(level=logging.INFO)


def main():
    sleep_interval = int(os.environ.get("SLEEP_INTERVAL", "60"))
    bucket_name = os.environ.get("BUCKET_NAME")
    document_endpoint_api = os.environ.get("DOCUMENT_ENDPOINT_API")

    if not bucket_name or not document_endpoint_api:
        logging.error("BUCKET_NAME and DOCUMENT_ENDPOINT_API environment variables must be set.")
        return

    storage_client = storage.Client()
    
    # Get the access token once per loop iteration, or refresh as needed.
    # For a long-running worker, refreshing it periodically might be better,
    # but for simplicity, we'll get it on each outer loop.
    access_token = os.environ.get("SERVICE_TOKEN")
    headers = {"Authorization": f"Bearer {access_token}"}

    while True:
        try:
            bucket = storage_client.get_bucket(bucket_name)
            blobs = bucket.list_blobs()

            for blob in blobs:
                logging.info(f"Processing file: {blob.name}")
                image_bytes = blob.download_as_bytes()

                files = {blob.name: (blob.name, image_bytes, blob.content_type)}
                try:
                    response = requests.post(document_endpoint_api, files=files, headers=headers)
                    response.raise_for_status() 
                    logging.info(f"API response for {blob.name}: {response.status_code} - {response.text}")
                except requests.exceptions.RequestException as e:
                    logging.error(f"Error calling API for {blob.name}: {e}")

        except Exception as e:
            logging.error(f"An error occurred: {e}")

        logging.info(f"Sleeping for {sleep_interval} seconds.")
        time.sleep(sleep_interval)

if __name__ == "__main__":
    main()
