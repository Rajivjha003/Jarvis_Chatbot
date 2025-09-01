from app.config import STORAGE_BACKEND
from app.storage.local import LocalStorage
# from app.storage.gcs import GCSStorage  # later

def get_storage():
    if STORAGE_BACKEND == "local":
        return LocalStorage()
    # elif STORAGE_BACKEND == "gcs":
    #     return GCSStorage(...)
    return LocalStorage()
