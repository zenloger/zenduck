# database.py
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, ForeignKey, Boolean, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import config
from contextlib import contextmanager

# Database setup
engine = create_engine(config.DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()



class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(String, unique=True, index=True)
    username = Column(String, nullable=True)
    first_name = Column(String)
    state = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    messages = relationship("Message", back_populates="user", cascade="all, delete-orphan")
    keys_progress = relationship("KeyProgress", back_populates="user", cascade="all, delete-orphan")
    
    def get_collected_keys(self):
        """Возвращает количество собранных ключей"""
        return len(self.keys_progress)
    
    def has_key(self, key_number):
        """Проверяет, есть ли ключ у пользователя"""
        return any(k.key_number == key_number for k in self.keys_progress)
    
    def __repr__(self):
        return f"<User {self.username}>"

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    role = Column(String)  # "user" or "bot"
    content = Column(Text)
    in_context = Column(Boolean, default=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="messages")

    def __repr__(self):
        return f"<Message {self.role}: {self.content[:50]}...>"

class KeyProgress(Base):
    __tablename__ = "keys_progress"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    key_number = Column(Integer)
    key_word = Column(String)
    obtained_at = Column(DateTime, default=datetime.utcnow)
    is_first_unlock = Column(Boolean, default=False)
    
    # Relationships
    user = relationship("User", back_populates="keys_progress")
    
    def __repr__(self):
        return f"<Key #{self.key_number}: {self.key_word}>"

class GlobalStats(Base):
    __tablename__ = "global_stats"
    
    id = Column(Integer, primary_key=True)
    key_number = Column(Integer, unique=True)
    first_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    first_user_name = Column(String)
    opened_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<GlobalStat Key#{self.key_number}: {self.first_user_name}>"

@contextmanager
def get_session():
    """Context manager для автоматического закрытия сессии"""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def init_db():
    """Инициализирует БД"""
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized")

def get_user_by_telegram_id(telegram_id):
    """Получить пользователя по Telegram ID"""
    with get_session() as session:
        user = session.query(User).filter_by(telegram_id=str(telegram_id)).first()
        return user

def create_user(telegram_id, username, first_name):
    """Создать нового пользователя"""
    with get_session() as session:
        user = User(
            telegram_id=str(telegram_id),
            username=username,
            first_name=first_name,
            state=config.DG__GREETING
        )
        session.add(user)
        session.commit()
        return user

def clear_context(user: User):
    with get_session() as session:
        session.query(Message).filter_by(user_id=user.id, in_context=True).update({
            "in_context": False
        })
        session.query(User).filter_by(id=user.id).update({
            "state": 0
        })
        

def get_messages_with_user(user: User):
    with get_session() as session:
        messages = session.query(Message).filter_by(user_id=user.id, in_context=True).all()
        messages = map(lambda msg: {"role": msg.role, "content": msg.content}, messages)
        return list(messages)

def save_message(user_id, role, content):
    """Сохранить сообщение в БД"""
    with get_session() as session:
        message = Message(user_id=user_id, role=role, content=content, in_context=True)
        session.add(message)
        session.commit()
        return message

def give_key_to_user(user_id, key_number, key_word):
    """Выдать ключ пользователю"""
    with get_session() as session:
    
        # Проверяем, не дали ли уже этот ключ
        existing = session.query(KeyProgress).filter_by(
            user_id=user_id, key_number=key_number
        ).first()
        
        if existing:
            return None
        
        # Проверяем, первый ли это ключ
        is_first = session.query(GlobalStats).filter_by(key_number=key_number).first() is None
        
        key_progress = KeyProgress(
            user_id=user_id,
            key_number=key_number,
            key_word=key_word,
            is_first_unlock=is_first
        )
        session.add(key_progress)
        
        # Если первый, то добавляем в global stats
        if is_first:
            user = session.query(User).get(user_id)
            global_stat = GlobalStats(
                key_number=key_number,
                first_user_id=user_id,
                first_user_name=user.first_name
            )
            session.add(global_stat)
        
        session.commit()
        return key_progress

def get_all_users_progress():
    """Получить прогресс всех пользователей"""
    with get_session() as session:
        users = session.query(User).all()
        progress = []
        
        for user in users:
            progress.append({
                "user_id": user.telegram_id,
                "name": user.first_name,
                "username": user.username,
                "keys_count": len(user.keys_progress),
                "keys": [k.key_word for k in user.keys_progress],
                "created_at": user.created_at.isoformat()
            })
        
        return progress

def get_global_stats():
    """Получить статистику первооткрывателей"""
    with get_session() as session:
        stats = session.query(GlobalStats).all()
        result = []
        
        for stat in stats:
            result.append({
                "key_number": stat.key_number,
                "first_user": stat.first_user_name,
                "opened_at": stat.opened_at.isoformat()
            })
        
        return result

# Base.metadata.drop_all(bind=engine)  # Удалить старые таблицы
Base.metadata.create_all(bind=engine)  # Создать новые