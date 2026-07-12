import random
from datetime import timedelta
import csv
import os
from pathlib import Path
from generator.config import *
from generator.models import Session, SessionEvent
from generator.infrastructure import InfrastructureSimulator

from generator.utils import duration, set_random_seed
from generator.error_codes import ERROR_CODES


class SyntheticLogGenerator:
    def __init__(self,total_sessions=TOTAL_SESSIONS):
        set_random_seed(RANDOM_SEED)
        self.total_sessions = total_sessions
        self.infrastructure = InfrastructureSimulator()
        self.total_sessions=total_sessions
        self.current_time=START_TIME
        self.sessions=[]

        self.output_dir = Path("data")
        self.output_dir.mkdir(exist_ok=True)

    ###################################################
    def choose_failure(self):
        labels=list(FAILURE_WEIGHTS.keys())
        weights=list(FAILURE_WEIGHTS.values())
        return random.choices(labels,weights=weights,k=1)[0]
    
    ###################################################
    def decide_session_result(self, metrics):
        score = 0
        # -----------------------
        if metrics["cpu"] > 90:
            score += 2

        elif metrics["cpu"] > 80:
            score += 1

        # -----------------------
        if metrics["latency"] > 250:
            score += 2

        elif metrics["latency"] > 150:
            score += 1

        # -----------------------
        if metrics["packet_loss"] > 5:
            score += 2

        elif metrics["packet_loss"] > 2:
            score += 1

        # -----------------------
        if metrics["concurrent_sessions"] > 90:
            score += 2

        elif metrics["concurrent_sessions"] > 70:
            score += 1

        # -----------------------
        if metrics["gateway_health"] == "Critical":
            return "GATEWAY_TIMEOUT"

        if metrics["server_health"] == "Critical":
            return "SERVER_BUSY"

        # -----------------------
        if score <= 1:
            return "SUCCESS"

        if score == 2:
            return random.choice([
                "SUCCESS",
                "NETWORK_FAILURE"
            ])

        if score == 3:
            return random.choice([
                "SUCCESS",
                "APP_FAILURE",
                "NETWORK_FAILURE"
            ])

        if score >= 4:
            return random.choice([
                "GATEWAY_TIMEOUT",
                "SERVER_BUSY",
                "NETWORK_FAILURE",
                "DATABASE_FAILURE"
            ])

        return "SUCCESS"

    
    ###################################################
    def create_event(
            self,
            timestamp,
            component,
            step,
            duration,
            cpu,
            memory,
            latency,
            level,
            message
    ):

        return SessionEvent(
            timestamp,
            level,
            component,
            step,
            duration,
            cpu,
            memory,
            latency,
            message
        )


    ###################################################
    def create_session(self,index):
        #metrics=self.generate_metrics()
        metrics = self.infrastructure.generate()
        #outcome=self.choose_failure()
        outcome = self.decide_session_result(metrics)

        # -------------------------------------------------------
        # Inject realistic patterns based on failure reason
        # -------------------------------------------------------

        if outcome == "GATEWAY_TIMEOUT":
            metrics["latency"] = random.randint(280, 450)
            metrics["packet_loss"] = round(random.uniform(4.0, 8.0), 2)
            gateway_time = duration(800, 1500)

        elif outcome == "SERVER_BUSY":
            metrics["cpu"] = random.randint(90, 100)
            metrics["memory"] = random.randint(85, 98)
            metrics["concurrent_sessions"] = random.randint(95, 120)
            gateway_time = duration(300, 600)

        elif outcome == "NETWORK_FAILURE":
            metrics["latency"] = random.randint(300, 500)
            metrics["packet_loss"] = round(random.uniform(5.0, 8.0), 2)
            metrics["cpu"] = random.randint(20, 50)
            gateway_time = duration(500, 900)

        elif outcome == "DATABASE_FAILURE":
            metrics["latency"] = random.randint(180, 280)
            metrics["cpu"] = random.randint(60, 80)
            app_launch = duration(2500, 5000)
            gateway_time = duration(300, 600)

        elif outcome == "APP_FAILURE":
            metrics["cpu"] = random.randint(40, 70)
            metrics["memory"] = random.randint(45, 70)
            app_launch = duration(3500, 7000)
            gateway_time = duration(250, 500)
        
        else:
            gateway_time = duration(100, 300)
            app_launch = duration(500, 2000)

        status="SUCCESS" if outcome=="SUCCESS" else "FAILED"
        session=Session(
            session_id=f"S{index:06}",
            user_id=f"USR{random.randint(1,2500):05}",
            server=random.choice(SERVERS),
            application=random.choice(APPLICATIONS),
            session_type=SESSION_TYPE,
            status=status,
            failure_reason=outcome,
            auth_time=duration(80,250),
            profile_time=duration(40,180),
            allocation_time=duration(20,120),
            rdp_time=duration(80,250),
            #gateway_time=duration(100,700),
            gateway_time=gateway_time,
            #app_launch_time=duration(500,3000),
            app_launch_time=app_launch,
            control_load_time=duration(100,700),
            total_time=0,
            cpu=metrics["cpu"],
            memory=metrics["memory"],
            latency=metrics["latency"],
            packet_loss=metrics["packet_loss"],
            concurrent_sessions=metrics["concurrent_sessions"],
            retry_count=metrics["retry_count"]

            #department = random.choice(DEPARTMENTS),
            #role = random.choice(ROLES),
            #gateway = random.choice(GATEWAYS),
            #hostname = random.choice(HOSTNAMES),
            #client_ip = f"10.20.{random.randint(1,50)}.{random.randint(10,240)}",
            #terminal_server = random.choice(SERVERS),
            #os_version = random.choice(OS_VERSIONS),
            #application_version = random.choice(APPLICATION_VERSIONS)
        )

        session.total_time=(
            session.auth_time+
            session.profile_time+
            session.allocation_time+
            session.rdp_time+
            session.gateway_time+
            session.app_launch_time+
            session.control_load_time
        )

        self.generate_workflow(session)
        return session

    ###################################################

    def generate_workflow(self,session):
        timestamp=self.current_time
        durations=[
            session.auth_time,
            session.profile_time,
            session.allocation_time,
            session.rdp_time,
            session.gateway_time,
            150,
            session.app_launch_time,
            session.control_load_time,
            50
        ]

        failure_index=-1
        if session.failure_reason!="SUCCESS":
            failure_index=FAILURE_STEP[session.failure_reason]

        for idx,(component,step) in enumerate(WORKFLOW):
            timestamp=timestamp+timedelta(milliseconds=durations[idx])
            if failure_index!=-1 and idx==failure_index:
                event=self.create_event(
                    timestamp,
                    component,
                    step,
                    durations[idx],
                    session.cpu,
                    session.memory,
                    session.latency,
                    "ERROR",
                    session.failure_reason
                )

                session.events.append(event)
                break

            event=self.create_event(
                timestamp,
                component,
                step,
                durations[idx],
                session.cpu,
                session.memory,
                session.latency,
                "INFO",
                f"{step} completed successfully"
            )

            session.events.append(event)
        self.current_time=timestamp+timedelta(seconds=2)

    ###################################################
    def generate(self):
        for i in range(1,self.total_sessions+1):
            self.sessions.append(self.create_session(i))
        return self.sessions
    
    ###################################################
    def format_log_line(self, session, event):

        return (
            f"{event.timestamp:%Y-%m-%d %H:%M:%S.%f}"[:-3]
            + f" {event.level:<5}"
            + f" Session={session.session_id}"
            + f" User={session.user_id}"
            + f" Server={session.server}"
            + f" Application={session.application}"
            + f" Component={event.component}"
            + f" Step={event.step}"
            + f" CPU={event.cpu}%"
            + f" Memory={event.memory}%"
            + f" Latency={event.latency}ms"
            + f" PacketLoss={session.packet_loss:.2f}%"
            + f' Message="{event.message}"'
        )
    
    ###################################################
    def export_logs(self, filename="application_logs.log"):
        logfile = self.output_dir / filename
        with open(logfile, "w", encoding="utf-8") as f:
            for session in self.sessions:
                for event in session.events:
                    f.write(self.format_log_line(session, event))
                    f.write("\n")
        print(f"Generated {logfile}")
    
    ###################################################
    def session_to_dict(self, session):

        return {
            "session_id": session.session_id,
            "user_id": session.user_id,
            "session_type": session.session_type,
            "server": session.server,
            "application": session.application,
            "cpu": session.cpu,
            "memory": session.memory,
            "latency": session.latency,
            "packet_loss": session.packet_loss,
            "concurrent_sessions": session.concurrent_sessions,
            "retry_count": session.retry_count,
            "auth_time": session.auth_time,
            "profile_time": session.profile_time,
            "allocation_time": session.allocation_time,
            "rdp_time": session.rdp_time,
            "gateway_time": session.gateway_time,
            "app_launch_time": session.app_launch_time,
            "control_load_time": session.control_load_time,
            "total_time": session.total_time,
            "status": session.status,
            "failure_reason": session.failure_reason
        }

    ###################################################
    def export_sessions_csv(self, filename="sessions.csv"):
        filepath = self.output_dir / filename
        rows = [self.session_to_dict(s) for s in self.sessions]
        with open(filepath, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        print(f"Generated {filepath}")
    
    ###################################################
    def export_unseen_csv(self, filename="unseen_sessions.csv"):
        filepath = self.output_dir / filename
        split = int(len(self.sessions) * TRAIN_SPLIT)
        unseen = self.sessions[split:]
        rows = [self.session_to_dict(s) for s in unseen]
        with open(filepath, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        print(f"Generated {filepath}")
    
    ###################################################
    def run(self):
        print("Generating synthetic sessions...")
        self.generate()

        print("Writing logs...")
        self.export_logs()

        print("Writing training dataset...")
        self.export_sessions_csv()

        print("Writing unseen dataset...")
        self.export_unseen_csv()

        print("Done.")