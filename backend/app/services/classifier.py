"""
Legal Document Category Classifier (`DocumentClassifier`).

What: Classifies uploaded contracts into legal domains (Rental/Lease, Employment,
      NDA, Consumer Loan, Freelance/Service, or General Legal Contract).
Why: Downstream risk heuristics and missing-clause checklists depend on knowing the
     contract type; word-boundary regexes prevent substring false positives (e.g. "nda" in "calendar").
Used by: `app/api/documents.py` (`upload_document`) and `backend/tests/test_backend.py`.
"""

import re
from typing import List, Dict, Any

class DocumentClassifier:
    """Keyword-frequency and title-pattern classifier for Indian/commercial legal contracts."""
    CATEGORIES = {
        "Rental / Lease Agreement": [
            "lease", "tenancy", "tenant", "landlord", "lessor", "lessee", "premises", 
            "security deposit", "rent", "monthly rent", "fixtures", "sublet", "vacating"
        ],
        "Employment Contract": [
            "employment", "employer", "employee", "salary", "remuneration", "probation", 
            "designation", "duties", "termination of employment", "non-compete", "notice period", "provident fund"
        ],
        "Non-Disclosure Agreement (NDA)": [
            "confidentiality", "non-disclosure", "disclosing party", "receiving party", 
            "proprietary information", "trade secrets", "confidential information"
        ],
        "Consumer Loan Agreement": [
            "loan", "borrower", "lender", "principal amount", "interest rate", "equated monthly installment", 
            "emi", "default interest", "hypothecation", "collateral", "repayment schedule"
        ],
        "Freelance / Service Agreement": [
            "service agreement", "consultant", "independent contractor", "scope of work", 
            "deliverables", "milestone", "client", "service provider", "intellectual property assignment"
        ]
    }

    @staticmethod
    def classify(text: str, filename: str = "") -> str:
        """Determines the best-matching contract category from filename + document body text."""
        combined = f"{filename} {text}".lower()
        
        # Check explicit title/phrase patterns first using word boundaries
        if re.search(r'\b(?:lease agreement|rent agreement|tenancy agreement|residential lease)\b', combined):
            return "Rental / Lease Agreement"
        if re.search(r'\b(?:employment agreement|employment contract|appointment letter|offer of employment)\b', combined):
            return "Employment Contract"
        if re.search(r'\b(?:non-disclosure|confidentiality agreement|nda)\b', combined):
            return "Non-Disclosure Agreement (NDA)"
        if re.search(r'\b(?:loan agreement|promissory note|facility agreement)\b', combined):
            return "Consumer Loan Agreement"
        if re.search(r'\b(?:service agreement|consulting agreement|freelance agreement)\b', combined):
            return "Freelance / Service Agreement"

        # Score based on keyword frequencies
        scores = {}
        for category, keywords in DocumentClassifier.CATEGORIES.items():
            count = sum(len(re.findall(r'\b' + re.escape(kw) + r'\b', combined)) for kw in keywords)
            scores[category] = count

        best_category = max(scores, key=scores.get)
        if scores[best_category] > 2:
            return best_category
            
        return "General Legal Contract"
