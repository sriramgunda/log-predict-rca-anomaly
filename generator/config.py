"""
Global configuration for synthetic session generation.
"""

from datetime import datetime

# -----------------------------
# Reproducibility
# -----------------------------

RANDOM_SEED = 42

# ----------------------------------------------------
# Dataset
# ----------------------------------------------------

TOTAL_SESSIONS = 10000

TRAIN_SPLIT = 0.80

START_TIME = datetime(2026, 7, 11, 9, 0, 0)

# ----------------------------------------------------
# Infrastructure
# ----------------------------------------------------

SERVERS = [
    "TS01",
    "TS02",
    "TS03",
    "TS04",
    "TS05",
    "TS06",
    "TS07",
    "TS08"
]

APPLICATIONS = [
    "SQL Server Management Studio",
    "Toad for Oracle",
    "SAP GUI",
    "Power BI Desktop",
    "Excel",
    "Chrome"
]

SESSION_TYPE = "WINDOWS"

# ----------------------------------------------------
# Workflow
# ----------------------------------------------------

WORKFLOW = [

    ("AuthService", "Authentication"),
    ("ProfileService", "Profile Loaded"),
    ("BrokerService", "Terminal Server Selected"),
    ("SessionService", "RDP Generated"),
    ("GatewayService", "Gateway Connected"),
    ("SessionService", "Windows Session Started"),
    ("AppLauncher", "Target Application Started"),
    ("ControlLoader", "Controls Loaded"),
    ("AuditService", "Session Ready")

]

# ----------------------------------------------------
# Failure mapping
# ----------------------------------------------------

FAILURE_STEP = {
    "AUTH_FAILURE":0,
    "PROFILE_FAILURE":1,
    "SERVER_BUSY":2,
    "RDP_FAILURE":3,
    "GATEWAY_TIMEOUT":4,
    "NETWORK_FAILURE":5,
    "APP_FAILURE":6,
    "DATABASE_FAILURE":7,
    "LICENSE_EXPIRED":7
}

# ----------------------------------------------------
# Probabilities
# ----------------------------------------------------

FAILURE_WEIGHTS = {
    "SUCCESS":0.75,
    "AUTH_FAILURE":0.04,
    "PROFILE_FAILURE":0.02,
    "SERVER_BUSY":0.03,
    "RDP_FAILURE":0.02,
    "GATEWAY_TIMEOUT":0.05,
    "NETWORK_FAILURE":0.03,
    "APP_FAILURE":0.03,
    "DATABASE_FAILURE":0.02,
    "LICENSE_EXPIRED":0.01
}

DEPARTMENTS = [
    "Finance",
    "HR",
    "Development",
    "Support",
    "Operations",
    "Security"
]

ROLES = [
    "Developer",
    "DBA",
    "Business Analyst",
    "Support Engineer",
    "Manager"
]

HOSTNAMES = [
    "WIN-CLIENT-001",
    "WIN-CLIENT-002",
    "WIN-CLIENT-003",
    "WIN-CLIENT-004"
]

GATEWAYS = [
    "GW01",
    "GW02",
    "GW03"
]

OS_VERSIONS = [
    "Windows 10",
    "Windows 11"
]

APPLICATION_VERSIONS = [
    "v15.2",
    "v16.0",
    "v17.1"
]