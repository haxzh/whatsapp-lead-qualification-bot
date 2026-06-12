from __future__ import annotations

import csv
import socket
from urllib.parse import quote
from datetime import datetime, timezone, timedelta
from pathlib import Path


def _force_ipv4_resolution() -> None:
    """Prefer IPv4 lookups so Google auth avoids the failing IPv6 TLS path."""
    original_getaddrinfo = socket.getaddrinfo

    def ipv4_only_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
        results = original_getaddrinfo(host, port, family, type, proto, flags)
        ipv4_results = [result for result in results if result[0] == socket.AF_INET]
        return ipv4_results or results

    socket.getaddrinfo = ipv4_only_getaddrinfo


class LeadStorage:
    """Persist leads to Google Sheets with a local CSV fallback."""

    headers = ["Name", "Business Type", "Monthly Orders", "Tag", "Timestamp"]
    google_sheet_id = "1USt1ankHJvdv9pbcUuwGEO8DPEaEX9Ex6BsOemoJUeU"
    worksheet_name = "Sheet1"

    def __init__(self) -> None:
        _force_ipv4_resolution()
        base_dir = Path(__file__).resolve().parent.parent
        self.csv_path = base_dir / "leads.csv"
        self.credentials_file = base_dir / "locaa-ai-dfe930087ee0.json"
        self._ensure_csv_exists()

    def _ensure_csv_exists(self) -> None:
        """Create the CSV file with headers if it does not already exist."""
        if self.csv_path.exists():
            return

        with self.csv_path.open("w", newline="", encoding="utf-8") as file_handle:
            writer = csv.writer(file_handle)
            writer.writerow(self.headers)

    def _timestamp(self) -> str:
        """Return an ISO 8601 timestamp in IST (UTC+5:30)."""
        ist = timezone(timedelta(hours=5, minutes=30))
        return datetime.now(ist).isoformat()

    def _write_to_csv(
        self,
        name: str,
        business_type: str,
        monthly_orders: int,
        tag: str,
    ) -> None:
        """Append a lead row to the local CSV file."""
        self._ensure_csv_exists()
        with self.csv_path.open("a", newline="", encoding="utf-8") as file_handle:
            writer = csv.writer(file_handle)
            writer.writerow([name, business_type, monthly_orders, tag, self._timestamp()])

    def _write_to_google_sheets(
        self,
        name: str,
        business_type: str,
        monthly_orders: int,
        tag: str,
    ) -> bool:
        """Try to write the lead to Google Sheets and return True on success."""
        if not self.google_sheet_id:
            return False

        if not self.credentials_file.exists():
            return False

        try:
            from google.oauth2.service_account import Credentials
            from google.auth.transport.requests import AuthorizedSession
        except Exception:
            return False

        try:
            scopes = ["https://www.googleapis.com/auth/spreadsheets"]
            credentials = Credentials.from_service_account_file(
                str(self.credentials_file),
                scopes=scopes,
            )

            session = AuthorizedSession(credentials)
            encoded_worksheet_name = quote(self.worksheet_name, safe="")
            url = (
                f"https://sheets.googleapis.com/v4/spreadsheets/{self.google_sheet_id}"
                f"/values/{encoded_worksheet_name}:append?valueInputOption=USER_ENTERED&insertDataOption=INSERT_ROWS"
            )
            payload = {
                "values": [
                    [name, business_type, monthly_orders, tag, self._timestamp()]
                ]
            }
            response = session.post(url, json=payload, timeout=30)
            if 200 <= response.status_code < 300:
                return True
            return False
        except Exception:
            return False

    def save_lead(
        self,
        name: str,
        business_type: str,
        monthly_orders: int,
        tag: str,
    ) -> None:
        """Save a lead using Google Sheets first, then CSV fallback."""
        saved_to_google_sheets = self._write_to_google_sheets(
            name=name,
            business_type=business_type,
            monthly_orders=monthly_orders,
            tag=tag,
        )
        if not saved_to_google_sheets:
            self._write_to_csv(
                name=name,
                business_type=business_type,
                monthly_orders=monthly_orders,
                tag=tag,
            )
