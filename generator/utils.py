import random
import numpy as np

def set_random_seed(seed: int = 42):
    """
    Initialize all random number generators used in the project.
    """
    random.seed(seed)
    np.random.seed(seed)

def random_cpu():
    return random.randint(20, 95)


def random_memory():
    return random.randint(25, 90)


def random_latency():
    return random.randint(5, 250)


def random_packet_loss():
    return round(random.uniform(0, 5), 2)


def random_sessions():
    return random.randint(5, 120)


def duration(low, high):
    return random.randint(low, high)