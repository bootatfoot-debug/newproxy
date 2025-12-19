import google.auth
from google.auth.transport.requests import Request
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_credentials():
    """
    Obtains Google default credentials.
    Ensure you have run 'gcloud auth application-default login' 
    or have GOOGLE_APPLICATION_CREDENTIALS set.
    """
    creds, project = google.auth.default(
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    return creds, project

def get_auth_headers():
    """
    Refreshes credentials if necessary and returns the Authorization header.
    """
    creds, _ = get_credentials()
    
    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            logger.warning("Credentials are not valid and cannot be refreshed.")

    # In some cases (like external accounts), creds.token might be None until refreshed/used.
    if not creds.token:
        creds.refresh(Request())
        
    return {
        "Authorization": f"Bearer {creds.token}",
        "X-Goog-User-Project": creds.quota_project_id if creds.quota_project_id else ""
    }
