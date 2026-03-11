import uuid


class PIISanitizer:
    """
    Intelligent PII Sanitization Engine
    Automatically selects sanitization technique
    and generates an audit report.
    """

    def __init__(self):

        # storage for token mapping
        self.token_store = {}

        # sanitization policy
        self.policy = {
            "EMAIL": "mask",
            "PHONE": "mask",
            "PAN": "redact",
            "AADHAAR": "mask",
            "IP": "tokenize",
            "PINCODE": "generalize"
        }

    def mask_data(self, value, pii_type):

        if pii_type == "PHONE":
            return value[:4] + "******"

        if pii_type == "EMAIL":
            name, domain = value.split("@")
            return name[:2] + "***@" + domain

        if pii_type == "AADHAAR":
            return "XXXX XXXX " + value[-4:]

        return "[MASKED]"

    def redact_data(self, pii_type):

        return f"[{pii_type}_REDACTED]"

    def tokenize_data(self, value):

        token = f"<TOKEN_{uuid.uuid4().hex[:6]}>"

        self.token_store[token] = value

        return token

    def generalize_data(self, value):

        return value[:4] + "XX"

    def sanitize(self, text, detected_pii):

        sanitized_text = text

        audit_report = []

        for pii in detected_pii:

            value = pii["value"]
            pii_type = pii["type"]

            method = self.policy.get(pii_type, "mask")

            if method == "mask":
                replacement = self.mask_data(value, pii_type)

            elif method == "redact":
                replacement = self.redact_data(pii_type)

            elif method == "tokenize":
                replacement = self.tokenize_data(value)

            elif method == "generalize":
                replacement = self.generalize_data(value)

            else:
                replacement = "[SANITIZED]"

            sanitized_text = sanitized_text.replace(value, replacement)

            audit_report.append({
                "type": pii_type,
                "value": value,
                "method": method.upper(),
                "sanitized": replacement
            })

        self.print_audit_report(audit_report)

        return sanitized_text


    def print_audit_report(self, report):

        print("\nPII AUDIT REPORT")
        print("-" * 65)
        print(f"{'TYPE':<10}{'VALUE':<25}{'METHOD':<12}{'SANITIZED'}")
        print("-" * 65)

        for item in report:

            print(
                f"{item['type']:<10}"
                f"{item['value']:<25}"
                f"{item['method']:<12}"
                f"{item['sanitized']}"
            )

        print("-" * 65)