from dataclasses import dataclass
from datetime import datetime


@dataclass
class Task:
    id: int
    subject: str
    deadline: str
    difficulty: int
    estimated_hours: float
    status: str
    priority_score: float
    created_at: str

    def days_until_deadline(self) -> int:
        deadline_dt = datetime.strptime(self.deadline, "%Y-%m-%d")
        return (deadline_dt - datetime.now()).days

    @classmethod
    def from_row(cls, row: tuple) -> "Task":
        return cls(
            id=row[0],
            subject=row[1],
            deadline=row[2],
            difficulty=row[3],
            estimated_hours=row[4],
            status=row[5],
            priority_score=row[6],
            created_at=row[7],
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "subject": self.subject,
            "deadline": self.deadline,
            "difficulty": self.difficulty,
            "estimated_hours": self.estimated_hours,
            "status": self.status,
            "priority_score": self.priority_score,
            "created_at": self.created_at,
        }
