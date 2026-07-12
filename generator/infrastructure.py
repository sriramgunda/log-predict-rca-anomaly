import random

class InfrastructureSimulator:

    """
    Simulates the health of backend infrastructure.

    Every session gets infrastructure metrics.

    These metrics influence failures.
    """

    def generate(self):

        cpu = random.randint(10, 95)
        memory = random.randint(20, 90)
        latency = random.randint(5, 400)
        packet_loss = round(random.uniform(0, 8), 2)
        disk_usage = random.randint(15, 95)
        concurrent_sessions = random.randint(5, 120)
        retry_count = random.randint(0, 2)
        
        gateway_health = random.choice([
            "Healthy",
            "Healthy",
            "Healthy",
            "Healthy",
            "Warning",
            "Critical"
        ])

        server_health = random.choice([
            "Healthy",
            "Healthy",
            "Healthy",
            "Warning",
            "Critical"
        ])

        return {
            "cpu": cpu,
            "memory": memory,
            "latency": latency,
            "packet_loss": packet_loss,
            "disk_usage": disk_usage,
            "concurrent_sessions": concurrent_sessions,
            "retry_count": retry_count,
            "gateway_health": gateway_health,
            "server_health": server_health
        }
