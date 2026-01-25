from sqlalchemy import Column, Integer, String, BigInteger, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database.base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True)  # Telegram ID
    username = Column(String, nullable=True)
    full_name = Column(String, nullable=True)
    points = Column(Integer, default=0)
    
    # Progress tracking - stores lesson index for each module: {0: 2, 1: 0, ...}
    module_progress = Column(JSON, default=dict)
    current_module_index = Column(Integer, default=0)  # Currently selected module
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    achievements = relationship("UserAchievement", back_populates="user", lazy="selectin")
    
    def get_lesson_in_module(self, module_index: int) -> int:
        """Get current lesson index within a specific module."""
        if self.module_progress is None:
            return 0
        return self.module_progress.get(str(module_index), 0)
    
    def get_total_completed_lessons(self) -> int:
        """Get total number of completed lessons across all modules."""
        if self.module_progress is None:
            return 0
        return sum(self.module_progress.values())

class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True)
    description = Column(String)
    points_reward = Column(Integer, default=0)

class UserAchievement(Base):
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"))
    achievement_id = Column(Integer, ForeignKey("achievements.id"))
    earned_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement")
