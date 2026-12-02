"""
Generated PDF Report Pydantic Schema.

What: Response schema (`ReportResponse`) returned when a PDF brief is generated.
Why: Provides the report ID, type, and download endpoint URL to callers.
Used by: `app/api/reports.py`.
"""

from pydantic import BaseModel
from datetime import datetime

class ReportResponse(BaseModel):
    id: int
    document_id: int
    report_type: str
    file_path: str
    download_url: str
    created_at: datetime

    class Config:
        from_attributes = True
