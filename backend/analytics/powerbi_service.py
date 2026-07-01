import requests
import logging
from datetime import datetime, timedelta
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


class PowerBIService:
    """Service class for Power BI Embedded API integration."""

    TOKEN_URL = 'https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token'
    RESOURCE = 'https://analysis.windows.net/powerbi/api'

    def __init__(self):
        self.tenant_id = settings.POWER_BI_TENANT_ID
        self.client_id = settings.POWER_BI_CLIENT_ID
        self.client_secret = settings.POWER_BI_CLIENT_SECRET
        self.workspace_id = settings.POWER_BI_WORKSPACE_ID
        self._access_token = None
        self._token_expires = None

    def _get_access_token(self):
        """Acquire an Azure AD access token for Power BI API."""
        if self._access_token and self._token_expires and timezone.now() < self._token_expires:
            return self._access_token

        url = self.TOKEN_URL.format(tenant_id=self.tenant_id)
        payload = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': f'{self.RESOURCE}/.default',
        }

        try:
            response = requests.post(url, data=payload, timeout=30)
            response.raise_for_status()
            token_data = response.json()
            self._access_token = token_data['access_token']
            expires_in = token_data.get('expires_in', 3600)
            self._token_expires = timezone.now() + timedelta(seconds=expires_in - 60)
            return self._access_token
        except requests.RequestException as e:
            logger.error(f"Failed to acquire Power BI access token: {e}")
            raise

    def _get_headers(self):
        """Return authorization headers for Power BI API calls."""
        token = self._get_access_token()
        return {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
        }

    def get_embed_token(self, report_id, workspace_id=None):
        """Generate an embed token for a specific Power BI report."""
        workspace_id = workspace_id or self.workspace_id
        url = f'https://api.powerbi.com/v1.0/myorg/groups/{workspace_id}/reports/{report_id}/GenerateToken'

        payload = {
            'accessLevel': 'View',
            'allowSaveAs': False,
        }

        try:
            response = requests.post(url, json=payload, headers=self._get_headers(), timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Failed to generate embed token for report {report_id}: {e}")
            raise

    def get_report(self, report_id, workspace_id=None):
        """Get details of a specific Power BI report."""
        workspace_id = workspace_id or self.workspace_id
        url = f'https://api.powerbi.com/v1.0/myorg/groups/{workspace_id}/reports/{report_id}'

        try:
            response = requests.get(url, headers=self._get_headers(), timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Failed to get report {report_id}: {e}")
            raise

    def get_workspace_reports(self, workspace_id=None):
        """List all reports in a workspace."""
        workspace_id = workspace_id or self.workspace_id
        url = f'https://api.powerbi.com/v1.0/myorg/groups/{workspace_id}/reports'

        try:
            response = requests.get(url, headers=self._get_headers(), timeout=30)
            response.raise_for_status()
            return response.json().get('value', [])
        except requests.RequestException as e:
            logger.error(f"Failed to list reports in workspace {workspace_id}: {e}")
            raise

    def get_embed_config(self, report_id, workspace_id=None):
        """Return complete embed configuration for the frontend."""
        workspace_id = workspace_id or self.workspace_id
        report_data = self.get_report(report_id, workspace_id)
        embed_token_data = self.get_embed_token(report_id, workspace_id)

        return {
            'reportId': report_id,
            'workspaceId': workspace_id,
            'embedUrl': report_data.get('embedUrl', ''),
            'accessToken': embed_token_data.get('token', ''),
            'tokenExpiry': embed_token_data.get('expiration', ''),
            'reportName': report_data.get('name', ''),
        }
