from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2AuthorizationCodeBearer
from sqlalchemy import create_engine, Column, String, Integer
from sqlalchemy.orm import sessionmaker, declarative_base
from keycloak import KeycloakOpenID
import os

# Настройки Keycloak
KEYCLOAK_URL = os.getenv("KEYCLOAK_URL", "http://localhost:8080")
KEYCLOAK_REALM = os.getenv("KEYCLOAK_REALM", "reports-realm")
KEYCLOAK_CLIENT_ID = os.getenv("KEYCLOAK_CLIENT_ID", "reports-api")
KEYCLOAK_CLIENT_SECRET = os.getenv("KEYCLOAK_CLIENT_SECRET", "")

# Настройки БД
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://olap_user:olap_password@olap_db:5432/olap_db")

# Инициализация Keycloak
keycloak_openid = KeycloakOpenID(
    server_url=KEYCLOAK_URL,
    client_id=KEYCLOAK_CLIENT_ID,
    realm_name=KEYCLOAK_REALM,
    client_secret_key=KEYCLOAK_CLIENT_SECRET,
)

# Схема аутентификации OAuth2
oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl=f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}/protocol/openid-connect/auth",
    tokenUrl=f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}/protocol/openid-connect/token",
)

app = FastAPI(title="Reports API", version="1.0.0")

# Подключение к БД
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Модель данных
class Report(Base):
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    user = Column(String, index=True)
    prothec_id = Column(String)
    data = Column(String)
    sensor_1 = Column(String)
    sensor_2 = Column(String)
    sensor_3 = Column(String)

# Зависимость для получения БД
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Зависимость для проверки аутентификации
async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        userinfo = keycloak_openid.userinfo(token)
        if not userinfo:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        return userinfo
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

@app.get("/reports")
async def get_report(
    current_user: dict = Depends(get_current_user),
    db = Depends(get_db)
):
    username = current_user.get("preferred_username")
    
    if not username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username not found in token"
        )
    
    # Ищем отчеты только для текущего пользователя
    reports = db.query(Report).filter(Report.user == username).all()
    
    if not reports:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No reports found for user {username}"
        )
    
    return [
        {
            "user": report.user,
            "prothec_id": report.prothec_id,
            "data": report.data,
            "sensor_1": report.sensor_1,
            "sensor_2": report.sensor_2,
            "sensor_3": report.sensor_3,
        }
        for report in reports
    ]

@app.get("/health")
async def health_check():
    return {"status": "healthy"}