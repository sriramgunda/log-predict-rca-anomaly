from generator.log_generator import SyntheticLogGenerator


def test():
    generator = SyntheticLogGenerator(total_sessions=5)

    sessions = generator.generate()

    for session in sessions:
        print("=" * 60)
        print(session.session_id, session.status, session.failure_reason)
        for event in session.events:
            print(event.timestamp, event.level, event.component, event.message)


generator = SyntheticLogGenerator(total_sessions=10000)
generator.run()