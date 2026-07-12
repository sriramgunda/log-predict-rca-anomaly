from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class SessionEvent:
    timestamp: datetime
    level: str
    component: str
    step: str
    duration_ms: int
    cpu: int
    memory: int
    latency: int
    message: str


@dataclass
class Session:

    # Identity
    session_id: str
    user_id: str

    # Infrastructure
    server: str
    application: str
    session_type: str

    # Session Status
    status: str
    failure_reason: str

    # Timing
    auth_time: int
    profile_time: int
    allocation_time: int
    rdp_time: int
    gateway_time: int
    app_launch_time: int
    control_load_time: int
    total_time: int

    # Infrastructure Metrics
    cpu: int
    memory: int
    latency: int
    packet_loss: float
    concurrent_sessions: int
    retry_count: int

    # Events
    events: list = field(default_factory=list)