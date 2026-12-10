import logging

audit_logger = logging.getLogger("vtissue.audit")
audit_logger.setLevel(logging.INFO)

if not audit_logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s AUDIT %(message)s"))
    audit_logger.addHandler(handler)


def log_login_attempt(email: str, success: bool, ip: str = "unknown"):
    status = "SUCCESS" if success else "FAILED"
    audit_logger.info(f"LOGIN {status} email={email} ip={ip}")


def log_order_action(action: str, order_id: str, email: str, ip: str = "unknown"):
    audit_logger.info(f"ORDER {action} order_id={order_id} email={email} ip={ip}")


def log_password_change(email: str, ip: str = "unknown"):
    audit_logger.info(f"PASSWORD_CHANGE email={email} ip={ip}")
