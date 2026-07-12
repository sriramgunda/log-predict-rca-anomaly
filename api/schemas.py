from pydantic import BaseModel


class SessionInput(BaseModel):
    session_type: str
    server: str
    application: str
    cpu: float
    memory: float
    latency: float
    packet_loss: float
    concurrent_sessions: int
    retry_count: int
    auth_time: float
    profile_time: float
    allocation_time: float
    rdp_time: float
    gateway_time: float
    app_launch_time: float
    control_load_time: float
    total_time: float