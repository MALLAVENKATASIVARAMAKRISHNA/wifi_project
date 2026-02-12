from sqlalchemy import create_engine, Column, String, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///./wifi.db")
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class WifiConfig(Base):
    __tablename__ = "wifi_config"
    id = Column(Integer, primary_key=True, index=True)
    ssid = Column(String)
    password = Column(String)

Base.metadata.create_all(bind=engine)